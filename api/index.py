"""
Vercel Serverless Function Entry Point
Converts FastAPI app to Vercel-compatible handler
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from frontend_web.frontend import app

# Import Mangum for ASGI to AWS Lambda/Vercel adapter
try:
    from mangum import Mangum
    handler = Mangum(app, lifespan="off")
except ImportError:
    # Fallback if mangum not installed
    print("Warning: mangum not installed. Install with: pip install mangum")
    handler = app

