"""
Career Routes (app/routes/career.py)
-------------------------------------
Career advising chat — the core feature.
Users send messages, Mistral responds with career guidance.
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from flask_login import login_required, current_user
import os

from app import db
from app.models import CareerSession, ChatMessage, StudentProfile
from app.services.mistral_service import (
    chat as mistral_chat,
    extract_skills,
    career_recommendations,
    gap_analysis,
    learning_roadmap,
    recommend_courses,
    job_search_suggestions,
    analyze_resume_text,
    generate_interview_questions,
    review_interview_answer,
    extract_text_from_pdf,
)
from app.models import Skill

career_bp = Blueprint('career', __name__)


def _get_profile(user):
    profile = StudentProfile.query.filter_by(user_id=user.id).first()
    if profile is None:
        profile = StudentProfile(user_id=user.id)
        db.session.add(profile)
        db.session.commit()
    return profile


@career_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    profile = _get_profile(current_user)
    if request.method == 'POST':
        profile.education = request.form.get('education', '').strip()
        profile.skills = request.form.get('skills', '').strip()
        profile.interests = request.form.get('interests', '').strip()
        profile.certifications = request.form.get('certifications', '').strip()
        profile.experience = request.form.get('experience', '').strip()
        profile.career_goal = request.form.get('career_goal', '').strip()
        db.session.commit()
        flash('Profile saved successfully.', 'success')
        return redirect(url_for('career.profile'))

    return render_template('career/profile.html', profile=profile)


@career_bp.route('/recommendations')
@login_required
def recommendations():
    profile = _get_profile(current_user)
    if not any([profile.education, profile.skills, profile.interests, profile.certifications, profile.experience, profile.career_goal]):
        flash('Please complete your student profile before viewing recommendations.', 'info')
        return redirect(url_for('career.profile'))

    profile_data = {
        'education': profile.education,
        'skills': profile.skills,
        'interests': profile.interests,
        'certifications': profile.certifications,
        'experience': profile.experience,
        'career_goal': profile.career_goal,
    }

    career_suggestions = career_recommendations(profile_data)
    gap_summary = gap_analysis(profile_data)
    roadmap = learning_roadmap(profile_data)
    course_recs = recommend_courses(profile_data)
    job_suggestions = job_search_suggestions(profile_data)

    return render_template(
        'career/recommendations.html',
        career_suggestions=career_suggestions,
        gap_summary=gap_summary,
        roadmap=roadmap,
        course_recs=course_recs,
        job_suggestions=job_suggestions,
    )


@career_bp.route('/resume', methods=['GET', 'POST'])
@login_required
def resume():
    result = None
    if request.method == 'POST':
        if 'resume' not in request.files:
            flash('Please upload a resume file.', 'danger')
            return redirect(url_for('career.resume'))

        file = request.files['resume']
        if file.filename == '':
            flash('Please select a file.', 'danger')
            return redirect(url_for('career.resume'))
        filename = file.filename
        # Only accept PDFs for resume upload
        if not filename.lower().endswith('.pdf'):
            flash('Only PDF resumes are supported.', 'danger')
            return redirect(url_for('career.resume'))

        safe_name = secure_filename(filename)
        filepath = f"{current_user.id}_{safe_name}"
        temp_dir = current_app.config.get('UPLOAD_FOLDER')
        saved_path = os.path.join(temp_dir, filepath)
        file.save(saved_path)

        try:
            resume_text = extract_text_from_pdf(saved_path)
            result = analyze_resume_text(resume_text)
        except Exception as exc:
            flash(str(exc), 'danger')
        finally:
            if os.path.exists(saved_path):
                os.remove(saved_path)

    return render_template('career/resume.html', result=result)


@career_bp.route('/interview', methods=['GET', 'POST'])
@login_required
def interview():
    generated = None
    feedback = None
    if request.method == 'POST':
        if 'generate_questions' in request.form:
            profile = _get_profile(current_user)
            profile_data = {
                'education': profile.education,
                'skills': profile.skills,
                'interests': profile.interests,
                'certifications': profile.certifications,
                'experience': profile.experience,
                'career_goal': profile.career_goal,
            }
            generated = generate_interview_questions(profile_data)
        elif 'review_answer' in request.form:
            question = request.form.get('question', '').strip()
            answer = request.form.get('answer', '').strip()
            if question and answer:
                feedback = review_interview_answer(question, answer)
            else:
                flash('Please provide both a question and your answer.', 'danger')

    return render_template('career/interview.html', generated=generated, feedback=feedback)


@career_bp.route('/')
@login_required
def sessions():
    """List all career advising sessions for the current user."""
    user_sessions = current_user.career_sessions.order_by(
        CareerSession.updated_at.desc()
    ).all()
    return render_template('career/sessions.html', sessions=user_sessions)


@career_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_session():
    """Create a new career advising session."""
    if request.method == 'GET':
        return render_template('career/new_session.html')

    title = ''
    if request.is_json:
        title = request.json.get('title', '').strip()
    else:
        title = request.form.get('title', '').strip()
    title = title or 'New Career Chat'

    session = CareerSession(user_id=current_user.id, title=title)
    db.session.add(session)
    db.session.commit()

    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify({'session_id': session.id})

    return redirect(url_for('career.chat_view', session_id=session.id))


@career_bp.route('/<int:session_id>')
@login_required
def chat_view(session_id: int):
    """Render the chat interface for a session."""
    session = CareerSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    messages = session.messages.all()
    return render_template('career/chat.html', session=session, messages=messages)


@career_bp.route('/<int:session_id>/send', methods=['POST'])
@login_required
def send_message(session_id: int):
    """Handle a user message: save it, call Mistral, save the reply."""
    session = CareerSession.query.filter_by(id=session_id, user_id=current_user.id).first_or_404()
    user_text = request.json.get('message', '').strip()

    if not user_text:
        return jsonify({'error': 'Empty message'}), 400

    # Save user message
    user_msg = ChatMessage(session_id=session.id, role='user', content=user_text)
    db.session.add(user_msg)
    db.session.commit()

    # Build conversation history for Mistral
    history = [
        {'role': m.role, 'content': m.content}
        for m in session.messages.all()
    ]

    # Get AI response
    try:
        ai_reply = mistral_chat(history)
    except Exception as exc:
        ai_reply = f'[Error contacting AI service: {exc}]'

    # Save AI message
    ai_msg = ChatMessage(session_id=session.id, role='assistant', content=ai_reply)
    db.session.add(ai_msg)
    db.session.commit()

    # Background: try to extract skills for dashboard analytics
    try:
        skills = extract_skills(ai_reply)
        for skill_name in skills:
            existing = Skill.query.filter_by(user_id=current_user.id, name=skill_name).first()
            if not existing:
                db.session.add(Skill(user_id=current_user.id, name=skill_name, recommended=True))
        db.session.commit()
    except Exception as exc:
        current_app.logger.exception('Skill extraction failed: %s', exc)

    return jsonify({
        'user_message': user_text,
        'ai_message': ai_reply,
    })
