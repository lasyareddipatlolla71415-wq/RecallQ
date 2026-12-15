from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from admin_routes import require_admin
from database import get_connection

router = APIRouter(prefix='/analytics', tags=['Admin Analytics'])

@router.get('/overview')
def analytics_overview(admin=Depends(require_admin)):
    conn = get_connection()
    try:
        def count(query):
            return conn.execute(query).fetchone()[0]
        def rows(query):
            return [dict(r) for r in conn.execute(query).fetchall()]
        sentiment = rows("SELECT COALESCE(sentiment,'Unknown') AS name, COUNT(*) AS value FROM chats GROUP BY 1")
        frustration = rows("SELECT COALESCE(frustration,'Unknown') AS name, COUNT(*) AS value FROM chats GROUP BY 1")
        priority = rows('SELECT priority AS name, COUNT(*) AS value FROM tickets GROUP BY priority')
        statuses = rows('SELECT status AS name, COUNT(*) AS value FROM tickets GROUP BY status')
        average = count("SELECT AVG(frustration_score) FROM chats WHERE analysis_status='success' AND frustration_score IS NOT NULL")
        successful = count("SELECT COUNT(*) FROM feedback WHERE status='resolved' AND memory_saved=1")
        failed = count("SELECT COUNT(*) FROM feedback WHERE status='not_resolved' AND memory_saved=1")
        environment = count('SELECT COUNT(*) FROM customer_environment WHERE memory_saved=1')
        agents = count('SELECT COUNT(*) FROM tickets WHERE resolution_memory_saved=1')
        total_chats = count('SELECT COUNT(*) FROM chats')
        memory_chats = count('SELECT COUNT(*) FROM chats WHERE memory_used=1')
        total_feedback = count('SELECT COUNT(*) FROM feedback')
        resolved_feedback = count("SELECT COUNT(*) FROM feedback WHERE status='resolved'")
        pending_feedback = count('SELECT COUNT(*) FROM feedback WHERE memory_saved=0')
        pending_environment = count('SELECT COUNT(*) FROM customer_environment WHERE memory_saved=0')
        pending_resolutions = count("SELECT COUNT(*) FROM tickets WHERE resolution_notes IS NOT NULL AND resolved_at IS NOT NULL AND resolution_memory_saved=0")
        conversations = rows("""SELECT DATE(created_at) AS date, COUNT(*) AS conversations,
            SUM(CASE WHEN memory_used=1 THEN 1 ELSE 0 END) AS memory_conversations
            FROM chats WHERE DATE(created_at)>=DATE('now','-29 days') GROUP BY 1 ORDER BY 1""")
        feedback_trends = rows("""SELECT DATE(created_at) AS date,
            SUM(CASE WHEN status='resolved' THEN 1 ELSE 0 END) AS successful,
            SUM(CASE WHEN status='not_resolved' THEN 1 ELSE 0 END) AS unsuccessful
            FROM feedback WHERE memory_saved=1 AND DATE(created_at)>=DATE('now','-29 days') GROUP BY 1 ORDER BY 1""")
        # Snapshot of currently synchronized records, grouped by record date.
        events = rows("""SELECT day, kind, COUNT(*) AS value FROM (
            SELECT DATE(created_at) AS day, CASE WHEN status='resolved' THEN 'successful' ELSE 'unsuccessful' END AS kind FROM feedback WHERE memory_saved=1
            UNION ALL SELECT DATE(updated_at), 'environment' FROM customer_environment WHERE memory_saved=1
            UNION ALL SELECT DATE(resolved_at), 'agent' FROM tickets WHERE resolution_memory_saved=1
            ) WHERE day IS NOT NULL GROUP BY day,kind ORDER BY day""")
        today = datetime.now(timezone.utc).date()
        start = today - timedelta(days=29)
        baseline = sum(r['value'] for r in events if r['day'] < start.isoformat())
        by_day = {}
        for r in events:
            by_day.setdefault(r['day'], {})[r['kind']] = r['value']
        cumulative = baseline
        evolution = []
        for offset in range(30):
            day = (start + timedelta(days=offset)).isoformat()
            values = {k: by_day.get(day, {}).get(k, 0) for k in ('successful','unsuccessful','environment','agent')}
            daily = sum(values.values())
            cumulative += daily
            evolution.append({'date': day, **values, 'daily_learned': daily, 'cumulative_learned': cumulative})
        return {
            'sentiment_distribution': sentiment, 'frustration_distribution': frustration,
            'priority_distribution': priority, 'ticket_status_distribution': statuses,
            'average_frustration_score': round(average,2) if average is not None else None,
            'analyzed_conversations': count("SELECT COUNT(*) FROM chats WHERE analysis_status='success'"),
            'high_frustration_conversations': count("SELECT COUNT(*) FROM chats WHERE frustration_score>=70 AND analysis_status='success'"),
            'automatic_tickets': count("SELECT COUNT(*) FROM tickets WHERE source='automatic'"),
            'manual_tickets': count("SELECT COUNT(*) FROM tickets WHERE source='manual'"),
            'successful_solutions': successful, 'failed_experiences': failed,
            'environment_memories': environment, 'agent_resolutions': agents,
            'total_learned_outcomes': successful+failed+environment+agents,
            'conversation_trends': conversations, 'learning_trends': feedback_trends,
            'learning_evolution': evolution, 'learning_baseline': baseline,
            'total_conversations': total_chats, 'memory_conversations': memory_chats,
            'memory_usage_percentage': round(100*memory_chats/total_chats,2) if total_chats else 0,
            'feedback_resolution_rate': round(100*resolved_feedback/total_feedback,2) if total_feedback else None,
            'pending_feedback': pending_feedback, 'pending_environment': pending_environment,
            'pending_resolutions': pending_resolutions,
            'pending_learning': pending_feedback+pending_environment+pending_resolutions,
            'learning_metric_note': 'Current synchronized database records grouped by record date, not an immutable synchronization history or direct Hindsight fact count. Dates are UTC.'
        }
    finally:
        conn.close()
