from pyngrok import ngrok
import ssl

ssl._create_default_https_context = ssl._create_unverified_context


ngrok.set_auth_token("3IJxY4YPVLFqC0qGzHvEtaMhvOj_5xBh2DvKAMqD9GXG3w6bc")
ngrok.kill()
public_url = ngrok.connect(8000, domain="hamlet-provoking-squatter.ngrok-free.dev")
print("Tunnel is live at:", public_url)

input("Press Enter to stop the tunnel...")