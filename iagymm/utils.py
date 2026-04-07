# iagymm/utils.py
import json
import base64

def encode_eval(payload: dict) -> str:
    """
    Recibe un dict (ej: {'edad':'20','peso':'70',...})
    Devuelve un string Base64 seguro para pegar.
    """
    # convertimos a JSON y luego a base64
    s = json.dumps(payload, ensure_ascii=False)
    b = s.encode('utf-8')
    return base64.urlsafe_b64encode(b).decode('utf-8')

def decode_eval(code: str) -> dict:
    """
    Recibe un string Base64 (generado por encode_eval).
    Devuelve el dict original.
    """
    try:
        b = base64.urlsafe_b64decode(code.encode('utf-8'))
        s = b.decode('utf-8')
        return json.loads(s)
    except Exception:
        return {}  # devuelve vacío si algo falla