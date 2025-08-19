from agents.template.config.settings import AgentSettings

def test_log_json_flag_present_default_false():
    s = AgentSettings()
    assert hasattr(s, 'log_json')
    assert s.log_json is False
