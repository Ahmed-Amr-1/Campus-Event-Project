from flask import Blueprint, render_template

from services.report_service import get_reports


report_bp = Blueprint("reports", __name__)


@report_bp.route("/reports")
def reports():
    data = get_reports()

    return render_template(
        "reports.html",
        data=data
    )