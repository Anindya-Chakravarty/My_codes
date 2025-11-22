"""
Database module to track applied jobs and avoid duplicate applications
"""
import sqlite3
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class JobDatabase:
    """Manages SQLite database for tracking job applications"""

    def __init__(self, db_path):
        self.db_path = db_path
        self.create_tables()

    def create_tables(self):
        """Create necessary database tables if they don't exist"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS applied_jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT UNIQUE NOT NULL,
                    job_title TEXT NOT NULL,
                    company_name TEXT NOT NULL,
                    location TEXT,
                    job_url TEXT,
                    applied_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    application_status TEXT DEFAULT 'applied',
                    keywords_matched TEXT,
                    notes TEXT
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS application_stats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE DEFAULT CURRENT_TIMESTAMP,
                    total_applications INTEGER DEFAULT 0,
                    successful_applications INTEGER DEFAULT 0,
                    failed_applications INTEGER DEFAULT 0,
                    jobs_scraped INTEGER DEFAULT 0
                )
            ''')

            conn.commit()
            conn.close()
            logger.info("Database tables created/verified successfully")
        except Exception as e:
            logger.error(f"Error creating database tables: {e}")
            raise

    def has_applied(self, job_id):
        """Check if we've already applied to this job"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM applied_jobs WHERE job_id = ?', (job_id,))
            count = cursor.fetchone()[0]
            conn.close()
            return count > 0
        except Exception as e:
            logger.error(f"Error checking if job applied: {e}")
            return False

    def has_applied_to_company(self, company_name):
        """Check if we've already applied to this company"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM applied_jobs WHERE company_name = ?', (company_name,))
            count = cursor.fetchone()[0]
            conn.close()
            return count > 0
        except Exception as e:
            logger.error(f"Error checking company applications: {e}")
            return False

    def add_application(self, job_id, job_title, company_name, location, job_url, keywords_matched=None, status='applied'):
        """Record a job application"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO applied_jobs (job_id, job_title, company_name, location, job_url, keywords_matched, application_status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (job_id, job_title, company_name, location, job_url, keywords_matched, status))
            conn.commit()
            conn.close()
            logger.info(f"Added application record for {job_title} at {company_name}")
            return True
        except sqlite3.IntegrityError:
            logger.warning(f"Job {job_id} already exists in database")
            return False
        except Exception as e:
            logger.error(f"Error adding application to database: {e}")
            return False

    def update_application_status(self, job_id, status, notes=None):
        """Update the status of a job application"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            if notes:
                cursor.execute('UPDATE applied_jobs SET application_status = ?, notes = ? WHERE job_id = ?',
                              (status, notes, job_id))
            else:
                cursor.execute('UPDATE applied_jobs SET application_status = ? WHERE job_id = ?',
                              (status, job_id))
            conn.commit()
            conn.close()
            logger.info(f"Updated application status for job {job_id} to {status}")
        except Exception as e:
            logger.error(f"Error updating application status: {e}")

    def get_application_stats(self, days=7):
        """Get application statistics for the last N days"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT
                    COUNT(*) as total,
                    SUM(CASE WHEN application_status = 'applied' THEN 1 ELSE 0 END) as successful,
                    SUM(CASE WHEN application_status = 'failed' THEN 1 ELSE 0 END) as failed
                FROM applied_jobs
                WHERE applied_date >= datetime('now', '-' || ? || ' days')
            ''', (days,))
            stats = cursor.fetchone()
            conn.close()
            return {
                'total': stats[0] or 0,
                'successful': stats[1] or 0,
                'failed': stats[2] or 0
            }
        except Exception as e:
            logger.error(f"Error getting application stats: {e}")
            return {'total': 0, 'successful': 0, 'failed': 0}

    def get_all_applications(self, limit=100):
        """Get all job applications"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT job_title, company_name, location, applied_date, application_status, job_url
                FROM applied_jobs
                ORDER BY applied_date DESC
                LIMIT ?
            ''', (limit,))
            applications = cursor.fetchall()
            conn.close()
            return applications
        except Exception as e:
            logger.error(f"Error fetching applications: {e}")
            return []
