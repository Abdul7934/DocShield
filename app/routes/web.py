from __future__ import annotations

import base64
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from flask import Blueprint, request, render_template, flash, redirect, url_for, session, current_app
from werkzeug.utils import secure_filename

from app.db import SessionLocal
from app.pipeline.analyzer import DocumentAnalyzer
from app.repositories.analysis_repo import AnalysisRepository
from app.repositories.user_repo import UserRepository
from app.storage import save_file
from app.utils.logger import log_analysis_event, log_user_action, log_security_event
from app.utils.validation import basic_sniff, sanitize_filename

web = Blueprint("web", __name__)


@web.route("/")
def index():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        analysis_repo = AnalysisRepository(db)
        
        user = user_repo.get_by_id(session["user_id"])
        if not user:
            session.clear()
            flash("User not found", "danger")
            return redirect(url_for("auth.login"))
        
        # Get user's recent analyses
        recent_analyses = analysis_repo.get_by_user(user.id, limit=5)
        
        return render_template("index.html", user=user, recent_analyses=recent_analyses)
    finally:
        db.close()


@web.route("/analyze", methods=["GET", "POST"])
def analyze():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file selected", "danger")
            return render_template("index.html")
        
        file = request.files["file"]
        if file.filename == "":
            flash("No file selected", "danger")
            return render_template("index.html")
        
        # Validate file
        file_bytes = file.read()
        is_valid, file_type = basic_sniff(file_bytes, file.filename)
        
        if not is_valid:
            log_security_event("Invalid file upload attempt", 
                             ip_address=request.remote_addr, 
                             user_id=session.get("user_id"),
                             filename=file.filename)
            flash(f"Invalid file: {file_type}", "danger")
            return render_template("index.html")
        
        # Sanitize filename
        safe_filename = sanitize_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{safe_filename}"
        
        try:
            # Save file
            storage_kind, file_path = save_file(file_bytes, filename)
            
            # Analyze document
            analyzer = DocumentAnalyzer()
            result = analyzer.analyze_file(file_path, file_type)
            
            # Save to database
            db = SessionLocal()
            try:
                analysis_repo = AnalysisRepository(db)
                record = analysis_repo.create(
                    original_filename=file.filename,
                    stored_path=file_path,
                    result=result,
                    user_id=session["user_id"]
                )
                
                log_analysis_event("Document analyzed successfully", 
                                 record_id=record.id,
                                 filename=file.filename,
                                 user_id=session["user_id"],
                                 score=result["score"],
                                 risk_label=result["risk_label"])
                
                return render_template("result.html", result=result, record_id=record.id)
            finally:
                db.close()
                
        except Exception as e:
            log_analysis_event("Analysis failed", 
                             filename=file.filename,
                             user_id=session.get("user_id"),
                             error=str(e))
            flash(f"Analysis failed: {str(e)}", "danger")
            return render_template("index.html")
    
    return render_template("index.html")


@web.route("/scan")
def scan():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    log_user_action("Accessed scan page", user_id=session.get("user_id"))
    return render_template("scan.html")


@web.route("/analyze-camera", methods=["POST"])
def analyze_camera():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    try:
        data = request.get_json()
        if not data or "image_base64" not in data:
            flash("No image data received", "danger")
            return redirect(url_for("web.scan"))
        
        # Decode base64 image
        image_data = data["image_base64"]
        if image_data.startswith("data:image"):
            image_data = image_data.split(",")[1]
        
        file_bytes = base64.b64decode(image_data)
        
        # Validate image
        is_valid, file_type = basic_sniff(file_bytes, "camera_capture.png")
        if not is_valid:
            flash("Invalid image data", "danger")
            return redirect(url_for("web.scan"))
        
        # Save image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"camera_{timestamp}.png"
        storage_kind, file_path = save_file(file_bytes, filename)
        
        # Analyze document
        analyzer = DocumentAnalyzer()
        result = analyzer.analyze_file(file_path)
        
        # Save to database
        db = SessionLocal()
        try:
            analysis_repo = AnalysisRepository(db)
            record = analysis_repo.create(
                original_filename="Camera Capture",
                stored_path=file_path,
                result=result,
                user_id=session["user_id"]
            )
            
            log_analysis_event("Camera capture analyzed", 
                             record_id=record.id,
                             user_id=session["user_id"],
                             score=result["score"],
                             risk_label=result["risk_label"])
            
            return render_template("result.html", result=result, record_id=record.id)
        finally:
            db.close()
            
    except Exception as e:
        log_analysis_event("Camera analysis failed", 
                         user_id=session.get("user_id"),
                         error=str(e))
        flash(f"Analysis failed: {str(e)}", "danger")
        return redirect(url_for("web.scan"))


@web.route("/download-report/<int:record_id>")
def download_report(record_id: int):
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    db = SessionLocal()
    try:
        analysis_repo = AnalysisRepository(db)
        record = analysis_repo.get(record_id)
        
        if not record:
            flash("Report not found", "danger")
            return redirect(url_for("web.index"))
        
        # Check if user owns this record or is admin
        if record.user_id != session["user_id"] and not session.get("is_admin"):
            log_security_event("Unauthorized report access attempt", 
                             ip_address=request.remote_addr,
                             user_id=session.get("user_id"),
                             record_id=record_id)
            flash("Access denied", "danger")
            return redirect(url_for("web.index"))
        
        # Generate PDF report
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
        from io import BytesIO
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30
        )
        story.append(Paragraph("DocuShield Analysis Report", title_style))
        story.append(Spacer(1, 12))
        
        # Document info
        story.append(Paragraph(f"<b>Document:</b> {record.original_filename}", styles["Normal"]))
        story.append(Paragraph(f"<b>Analysis Date:</b> {record.created_at.strftime('%B %d, %Y at %I:%M %p')}", styles["Normal"]))
        story.append(Paragraph(f"<b>Risk Score:</b> {record.score}/100", styles["Normal"]))
        story.append(Paragraph(f"<b>Risk Level:</b> {record.risk_label}", styles["Normal"]))
        story.append(Spacer(1, 20))
        
        # Risk assessment
        risk_color = {
            "Safe": colors.green,
            "Suspicious": colors.orange,
            "High Risk": colors.red
        }.get(record.risk_label, colors.black)
        
        story.append(Paragraph(f"<b>Risk Assessment:</b>", styles["Heading2"]))
        story.append(Paragraph(f"<font color='{risk_color}'>{record.risk_label}</font>", styles["Normal"]))
        story.append(Spacer(1, 12))
        
        # Analysis details
        if record.nlp:
            story.append(Paragraph("<b>Text Analysis:</b>", styles["Heading3"]))
            nlp_data = record.nlp
            if isinstance(nlp_data, str):
                nlp_data = json.loads(nlp_data)
            
            nlp_table_data = [["Check", "Status", "Details"]]
            for check, details in nlp_data.items():
                if isinstance(details, dict):
                    status = "⚠️" if details.get("suspicious", False) else "✅"
                    detail_text = details.get("reason", "Passed")
                else:
                    status = "✅"
                    detail_text = str(details)
                nlp_table_data.append([check, status, detail_text])
            
            nlp_table = Table(nlp_table_data)
            nlp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(nlp_table)
            story.append(Spacer(1, 12))
        
        if record.image:
            story.append(Paragraph("<b>Image Analysis:</b>", styles["Heading3"]))
            image_data = record.image
            if isinstance(image_data, str):
                image_data = json.loads(image_data)
            
            image_table_data = [["Metric", "Value", "Assessment"]]
            for metric, details in image_data.items():
                if isinstance(details, dict):
                    value = details.get("value", "N/A")
                    assessment = details.get("assessment", "Normal")
                else:
                    value = str(details)
                    assessment = "Normal"
                image_table_data.append([metric, value, assessment])
            
            image_table = Table(image_table_data)
            image_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(image_table)
            story.append(Spacer(1, 12))
        
        # OCR Text (if available)
        if record.ocr_text:
            story.append(Paragraph("<b>Extracted Text:</b>", styles["Heading3"]))
            story.append(Paragraph(record.ocr_text[:500] + "..." if len(record.ocr_text) > 500 else record.ocr_text, styles["Normal"]))
            story.append(Spacer(1, 12))
        
        # Footer
        story.append(Spacer(1, 20))
        story.append(Paragraph("Generated by DocuShield - Intelligent Document Fraud Detection System", styles["Italic"]))
        
        doc.build(story)
        buffer.seek(0)
        
        log_user_action("Downloaded analysis report", 
                       user_id=session.get("user_id"),
                       record_id=record_id)
        
        from flask import send_file
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f"docushield_report_{record_id}.pdf",
            mimetype="application/pdf"
        )
        
    finally:
        db.close()


@web.route("/history")
def history():
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    
    db = SessionLocal()
    try:
        analysis_repo = AnalysisRepository(db)
        user_repo = UserRepository(db)
        
        user = user_repo.get_by_id(session["user_id"])
        if not user:
            session.clear()
            flash("User not found", "danger")
            return redirect(url_for("auth.login"))
        
        # Get user's analysis history
        analyses = analysis_repo.get_by_user(user.id, limit=50)
        
        log_user_action("Viewed analysis history", user_id=user.id)
        
        return render_template("history.html", analyses=analyses, user=user)
    finally:
        db.close() 