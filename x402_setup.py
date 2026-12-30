"""Optional x402 testnet middleware. No payment is accepted without explicit configuration."""
import os
def configure_x402(app):
    if os.getenv("X402_ENABLED", "false").lower() != "true":
        return False
    address=os.getenv("X402_TESTNET_ADDRESS","")
    if not (address.startswith("0x") and len(address)==42 and all(c in "0123456789abcdefABCDEF" for c in address[2:])):
        raise RuntimeError("X402_ENABLED requires valid X402_TESTNET_ADDRESS (public wallet address only)")
    from x402.http.middleware.fastapi import PaymentMiddlewareASGI
    from x402.http import HTTPFacilitatorClient, FacilitatorConfig, PaymentOption
    from x402.http.types import RouteConfig
    from x402.server import x402ResourceServer
    from x402.extensions.bazaar import bazaar_resource_server_extension, declare_discovery_extension, OutputConfig
    from x402.mechanisms.evm.exact import ExactEvmServerScheme
    facilitator=os.getenv("X402_FACILITATOR_URL","")
    if not facilitator.startswith("https://"):
        raise RuntimeError("Set X402_FACILITATOR_URL to a verified HTTPS Base Sepolia facilitator")
    server=x402ResourceServer(HTTPFacilitatorClient(FacilitatorConfig(url=facilitator)))
    server.register_extension(bazaar_resource_server_extension)
    server.register("eip155:84532",ExactEvmServerScheme())
    payment=PaymentOption(scheme="exact",price="$0.005",network="eip155:84532",pay_to=address)
    routes={"GET /premium/sample":RouteConfig(accepts=[payment]), "POST /v1/extract":RouteConfig(accepts=[payment], mime_type="application/json", description="Extract known fields from short text; no external AI required.", extensions=declare_discovery_extension(
        input={"text":"Honda Civic 2020 R$ 95.000","fields":["model","year","price_brl"]},
        input_schema={"properties":{"text":{"type":"string","maxLength":4000},"fields":{"type":"array","items":{"type":"string","enum":["model","year","mileage_km","price_brl","email"]}}},"required":["text","fields"]},
        output=OutputConfig(example={"data":{"model":"Honda Civic","year":2020,"price_brl":95000},"unmatched_fields":[]})
    ))}
    app.add_middleware(PaymentMiddlewareASGI,routes=routes,server=server)
    return True
