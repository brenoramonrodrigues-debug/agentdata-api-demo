from fastapi.testclient import TestClient
from main import app
client=TestClient(app)
def test_extract():
    r=client.post("/v1/extract",json={"text":"Honda Civic 2020, 65 mil km, R$ 95.000","fields":["model","year","mileage_km","price_brl","email"]})
    assert r.status_code==200
    assert r.json()=={"data":{"model":"Honda Civic","year":2020,"mileage_km":65000,"price_brl":95000.0,"email":None},"unmatched_fields":["email"]}
def test_preview_limit():
    assert client.post("/v1/extract/preview",json={"text":"a"*501,"fields":["year"]}).status_code==413

def test_x402_middleware_loads():
    import os, subprocess, sys
    env={**os.environ,"X402_ENABLED":"true","X402_TESTNET_ADDRESS":"0x"+"1"*40,"X402_FACILITATOR_URL":"https://x402.org/facilitator"}
    result=subprocess.run([sys.executable,"-c","from main import app, X402_ACTIVE; assert X402_ACTIVE; assert app.user_middleware"],env=env,capture_output=True,text=True)
    assert result.returncode==0, result.stderr
