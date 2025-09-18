#!/usr/bin/env python3
"""
Main entry point for Watson RAG Assistant
"""

from app.flask_app import create_app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=False)
