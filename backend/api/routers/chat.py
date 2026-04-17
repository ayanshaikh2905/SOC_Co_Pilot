import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict

from api.state import get_flagged_incidents
from llm.client import stream_chat

router = APIRouter(prefix="/incidents", tags=["copilot"])

class ChatRequest(BaseModel):
    messages: List[Dict[str, str]]

def _build_system_prompt(incident) -> str:
    """Build a context-rich system prompt for the incident."""
    
    # Extract top 5 alerts by suspicion
    top_alerts = sorted(incident.incident.alerts, key=lambda a: a.SuspicionLevel, reverse=True)[:5]
    alert_details = "\\n".join([
        f"- {a.AlertTitle} (Suspicion: {a.SuspicionLevel:.2f}, IP: {a.IpAddress}, User: {a.AccountUpn}, Device: {a.DeviceName})"
        for a in top_alerts
    ])
    
    return f"""You are an expert Security Operations Center (SOC) AI Co-Pilot.
You are assisting a human analyst investigate Incident #{incident.incident.IncidentId}.

INCIDENT CONTEXT:
- Overall Grade: {incident.incident.IncidentGrade}
- Highest Severity Flag: {incident.highest_severity}
- Unique IPs involved: {', '.join(incident.incident.unique_ips) if incident.incident.unique_ips else 'None'}
- Unique Accounts: {', '.join(incident.incident.unique_accounts) if incident.incident.unique_accounts else 'None'}
- Unique Devices: {', '.join(incident.incident.unique_devices) if incident.incident.unique_devices else 'None'}
- Alerts correlated: {incident.incident.alert_count}
- MITRE Techniques detected: {', '.join(incident.incident.mitre_techniques) if incident.incident.mitre_techniques else 'None'}
- Top Suspicion Score among alerts: {incident.incident.max_suspicion:.2f}

DETECTION FLAGS TRIGGERED:
{chr(10).join([f"- {f.rule_name} ({f.severity}) - {f.description}" for f in incident.flags]) if incident.flags else 'None'}

MOST SUSPICIOUS ALERTS (Top 5):
{alert_details if alert_details else 'None'}

Be concise, highly technical, and direct. When the user asks questions, refer strictly to the above facts. Avoid repeating the entire context unless asked. Provide actionable SOC remediation advice where appropriate."""

@router.post("/{incident_id}/chat")
async def copilot_chat(incident_id: int, request: ChatRequest):
    """
    Stream a conversational response from Ollama given a chat history.
    Automatically injects incident context into the system prompt.
    """
    all_incidents = get_flagged_incidents()
    incident = next((i for i in all_incidents if i.incident.IncidentId == incident_id), None)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    system_msg = {"role": "system", "content": _build_system_prompt(incident)}
    
    # Prepend the system prompt to the user's message history
    # Ollama Llama3 template crashes with 500 if the history starts with an 'assistant' role.
    sanitized_messages = []
    
    # Strip any leading assistant greetings that were generated locally by the React UI
    for idx, m in enumerate(request.messages):
        if idx == 0 and m.get("role") == "assistant":
            continue
        sanitized_messages.append(m)
        
    full_messages = [system_msg] + sanitized_messages

    # Return a StreamingResponse utilizing the Ollama generator
    return StreamingResponse(
        stream_chat(full_messages),
        media_type="text/plain"
    )
