import pytest
import requests
@pytest.fixture(scope="session")
def test_token():
    """获取并返回会话级别的Token"""
    response =requests.post(
    "https://api.example.com/login",
    json={"username":"test","password":"pass123"}
    )
    return response.json()["access token"]
@pytest.fixture
def test_session(test_token):
    """创建带有认证Token的session"""
    session =requests.session()
    session.headers.update({"Authorization": f"Bearer {test_token}"})
    return session
def test_protected_api(test_session):
    # """测试需要Token认证的API"""
    response = test_session.get("https://api.example.com/protected")
    assert response.status_code == 200