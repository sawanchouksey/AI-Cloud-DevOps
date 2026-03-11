"""
AWS Lambda handler — wraps the FastAPI app with Mangum for Lambda compatibility.
"""

from mangum import Mangum
from server import app

handler = Mangum(app)
