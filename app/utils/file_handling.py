import logging
from fastapi import UploadFile
import os

logger = logging.getLogger(__name__)


class FileUploadService:
    """
    File upload service for ID proofs
    SECURITY ISSUE: Unsafe file upload validation
    """
    
    ALLOWED_EXTENSIONS = ['pdf', 'jpg', 'jpeg', 'png']
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    @staticmethod
    def validate_file(file: UploadFile) -> bool:
        """
        Validate uploaded file
        SECURITY ISSUE: Insufficient validation
        """
        # SECURITY ISSUE: Only checking extension, not file content
        if not file.filename:
            return False
        
        # SECURITY ISSUE: Extension-based validation is weak
        ext = file.filename.split('.')[-1].lower()
        if ext not in FileUploadService.ALLOWED_EXTENSIONS:
            logger.warning(f"Invalid file extension: {ext}")
            return False
        
        # SECURITY ISSUE: Size check is not enforced on actual content
        # SECURITY ISSUE: No check for malicious content
        
        return True
    
    @staticmethod
    def save_id_proof(file: UploadFile, user_id: int, proof_type: str) -> str:
        """
        Save ID proof file
        SECURITY ISSUE: Predictable file path, no sanitization
        """
        if not FileUploadService.validate_file(file):
            raise Exception("Invalid file")
        
        # SECURITY ISSUE: Predictable file naming - allows path traversal
        # SECURITY ISSUE: No file content validation
        upload_dir = f"uploads/{user_id}/id_proofs"
        os.makedirs(upload_dir, exist_ok=True)
        
        # SECURITY ISSUE: File name not sanitized
        file_path = f"{upload_dir}/{proof_type}_{file.filename}"
        
        try:
            with open(file_path, "wb") as f:
                content = file.file.read()
                f.write(content)
            
            logger.info(f"File uploaded: {file_path} for user {user_id}")
            return file_path
        except Exception as e:
            # SECURITY ISSUE: Exposing file system details
            logger.error(f"File upload failed: {str(e)}")
            raise Exception(f"Upload failed: {str(e)}")


class ReportExportService:
    """
    Export reports in various formats
    SECURITY ISSUE: Command injection vulnerability
    """
    
    @staticmethod
    def export_to_csv(data: list, columns: list, filename: str) -> str:
        """Export data to CSV"""
        import csv
        
        # SECURITY ISSUE: Filename not sanitized
        file_path = f"exports/{filename}.csv"
        
        try:
            with open(file_path, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()
                writer.writerows(data)
            
            logger.info(f"Report exported: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"CSV export failed: {str(e)}")
            raise
    
    @staticmethod
    def generate_report_pdf(data: dict, filename: str):
        """
        Generate PDF report
        SECURITY ISSUE: Command injection possible through filename
        """
        # SECURITY ISSUE: Unsanitized filename used in shell command
        import subprocess
        
        output_file = f"exports/{filename}.pdf"
        
        try:
            # SECURITY ISSUE: Using shell=True with unsanitized input
            cmd = f"echo '{data}' | convert text:- {output_file}"
            subprocess.run(cmd, shell=True, check=True)  # DANGEROUS
            
            return output_file
        except subprocess.CalledProcessError as e:
            # SECURITY ISSUE: Exposing error details
            logger.error(f"PDF generation failed: {str(e)}")
            raise
