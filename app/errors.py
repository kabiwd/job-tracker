"""
Custom error handlers for 403, 404, 500.
"""

from flask import render_template


def register_error_handlers(app):

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/403.html", title="Access Denied"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html", title="Page Not Found"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("errors/500.html", title="Server Error"), 500
