import time, sys
from pyngrok import ngrok

# Ensure authtoken is configured
ngrok.set_auth_token("3KJZzeYyUMpAb2CC5xRtSix3eNF_2dzUbXY3HBXddkmeSdvUc")

try:
    tunnel = ngrok.connect(5000, domain="overshoot-immortal-recount.ngrok-free.dev")
    print(f"NGROK_ACTIVE_URL: {tunnel.public_url}")
except Exception as e:
    print(f"Error using custom domain: {e}, falling back to dynamic url...")
    tunnel = ngrok.connect(5000)
    print(f"NGROK_ACTIVE_URL: {tunnel.public_url}")

sys.stdout.flush()

# Keep tunnel alive
ngrok_process = ngrok.get_ngrok_process()
try:
    ngrok_process.proc.wait()
except KeyboardInterrupt:
    print("Shutting down tunnel...")
    ngrok.kill()
