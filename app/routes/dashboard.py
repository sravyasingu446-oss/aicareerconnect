"""
Dashboard Routes (app/routes/dashboard.py)
-------------------------------------------
Dynamic dashboard showing career analytics, skill breakdowns,
and session statistics — rendered with Plotly charts.
"""

import json
from flask import Blueprint, render_template
from flask_login import login_required, current_user

import plotly
import plotly.graph_objs as go

from app.models import CareerSession, ChatMessage, Skill

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def overview():
    """Main dashboard view with dynamic Plotly charts."""

    # ── Metric cards ──────────────────────────────────────────────────
    total_sessions = current_user.career_sessions.count()
    total_messages = ChatMessage.query.join(CareerSession).filter(
        CareerSession.user_id == current_user.id
    ).count()
    total_skills = Skill.query.filter_by(user_id=current_user.id).count()

    # ── Skills bar chart ──────────────────────────────────────────────
    skills = Skill.query.filter_by(user_id=current_user.id).all()
    skill_names = [s.name for s in skills]
    skill_values = [s.proficiency for s in skills]

    skills_chart = json.dumps(
        [go.Bar(x=skill_names, y=skill_values, marker_color='#6366f1')],
        cls=plotly.utils.PlotlyJSONEncoder,
    )
    skills_layout = json.dumps(
        go.Layout(title='Your Skills', template='plotly_dark',
                  paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'),
        cls=plotly.utils.PlotlyJSONEncoder,
    )

    # ── Sessions over time ────────────────────────────────────────────
    sessions = current_user.career_sessions.order_by(CareerSession.created_at).all()
    session_dates = [s.created_at.strftime('%Y-%m-%d') for s in sessions]
    session_counts = list(range(1, len(sessions) + 1))

    timeline_chart = json.dumps(
        [go.Scatter(x=session_dates, y=session_counts, mode='lines+markers',
                    line=dict(color='#22d3ee'))],
        cls=plotly.utils.PlotlyJSONEncoder,
    )
    timeline_layout = json.dumps(
        go.Layout(title='Sessions Over Time', template='plotly_dark',
                  paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'),
        cls=plotly.utils.PlotlyJSONEncoder,
    )

    return render_template(
        'dashboard/overview.html',
        total_sessions=total_sessions,
        total_messages=total_messages,
        total_skills=total_skills,
        skills_chart=skills_chart,
        skills_layout=skills_layout,
        timeline_chart=timeline_chart,
        timeline_layout=timeline_layout,
    )
