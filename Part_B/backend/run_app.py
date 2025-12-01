"""
Run the Flask application
This script ensures all dependencies are available and runs the app
"""

import sys
from pathlib import Path

# Add venv site-packages to path if they exist
venv_site_packages = Path(__file__).parent / "venv" / "Lib" / "site-packages"
if venv_site_packages.exists():
    sys.path.insert(0, str(venv_site_packages))

# Also add current directory
sys.path.insert(0, str(Path(__file__).parent))

# Now import and run the app
if __name__ == '__main__':
    from app import app
    print("\n" + "="*50)
    print("Starting Elimu Hub API")
    print("="*50)
    print("Backend running on: http://localhost:5000")
    print("API endpoints:")
    print("  - GET  /api/health")
    print("  - POST /api/query")
    print("  - POST /api/recommend")
    print("  - GET  /api/concepts/<concept_name>")
    print("  - POST /api/feedback")
    print("="*50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)


