import pytest
import os
from server.interfaces.whatsapp_notifier import send_immediate_alert, handle_quick_reply
from server.tasks.weekly_digest import generate_weekly_digest

def setup_module(module):
    os.environ["ENV"] = "TEST"

def test_whatsapp_immediate_alert_routing():
    # 1. Test Time-Sensitive Delta (Should push)
    delta_filing = {
        "action_type": "filing_required",
        "message": "A new ITC-04 filing is required. \n\nDISCLAIMER: AI Tool..."
    }
    
    res = send_immediate_alert("user_123", delta_filing, "Turnover > 5Cr", "GST Circular 105")
    assert res["delivered"] is True
    assert "Escalate to RiteOfWay" in res["buttons"]
    assert "DISCLAIMER" in res["message"]
    
    # 2. Test Non-Time-Sensitive Delta (Should drop)
    delta_no_action = {
        "action_type": "no_action",
        "message": "Fully compliant.\n\nDISCLAIMER..."
    }
    res_drop = send_immediate_alert("user_123", delta_no_action, "Turnover > 5Cr", "GST Circular 105")
    assert res_drop is False

def test_whatsapp_quick_replies():
    # Test routing logic for the quick-reply webhook
    assert handle_quick_reply("user_123", "d1", "Not Applicable") == "feedback_routed"
    assert handle_quick_reply("user_123", "d1", "Send to ForgeSign") == "forgesign_triggered"
    assert handle_quick_reply("user_123", "d1", "Handled Manually") == "resolved_manually"

def test_weekly_digest():
    res = generate_weekly_digest("user_123")
    assert res["status"] == "dispatched"
    assert "State Labour Notification 44B" in res["digest_content"]
    assert "Quiet Log:" in res["digest_content"]
