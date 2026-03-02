"""
Database models and utilities using SQLAlchemy.
Provides connection management and ORM models for all tables.
"""
import os
from datetime import datetime
from typing import Optional
from contextlib import contextmanager

from sqlalchemy import (
    create_engine, 
    Column, Integer, String, Text, DateTime, Boolean, Float, ForeignKey,
    UniqueConstraint, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session

Base = declarative_base()


class Run(Base):
    """Represents a single fetch/score cycle."""
    __tablename__ = 'runs'
    
    id = Column(Integer, primary_key=True)
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    query_hash = Column(String(64), nullable=False)  # Hash of search params to detect duplicates
    status = Column(String(20), default='running')  # running, completed, failed
    jobs_fetched = Column(Integer, default=0)
    jobs_scored = Column(Integer, default=0)
    
    # Relationships
    jobs = relationship('Job', back_populates='first_seen_run')
    scores = relationship('JobScore', back_populates='run')
    resume_variants = relationship('ResumeVariant', back_populates='run')


class Job(Base):
    """Represents a job posting."""
    __tablename__ = 'jobs'
    
    id = Column(Integer, primary_key=True)
    source = Column(String(50), nullable=False)  # indeed, linkedin, etc.
    external_id = Column(String(200), nullable=True)  # Job ID from the source
    title = Column(String(500), nullable=False)
    company = Column(String(500), nullable=False)
    location = Column(String(500), nullable=True)
    is_remote = Column(Boolean, default=False)
    url = Column(String(1000), nullable=False, unique=True)  # Unique constraint
    description = Column(Text, nullable=True)
    posted_date = Column(DateTime, nullable=True)
    first_seen_run_id = Column(Integer, ForeignKey('runs.id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    first_seen_run = relationship('Run', back_populates='jobs')
    scores = relationship('JobScore', back_populates='job', cascade='all, delete-orphan')
    applications = relationship('Application', back_populates='job', cascade='all, delete-orphan')
    resume_variants = relationship('ResumeVariant', back_populates='job', cascade='all, delete-orphan')
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_job_source', 'source'),
        Index('idx_job_company', 'company'),
        Index('idx_job_posted_date', 'posted_date'),
    )


class JobScore(Base):
    """Represents a scoring result for a job in a specific run."""
    __tablename__ = 'job_scores'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('jobs.id'), nullable=False)
    run_id = Column(Integer, ForeignKey('runs.id'), nullable=False)
    score = Column(Integer, nullable=False)  # 0-100
    reasons_json = Column(Text, nullable=False)  # JSON with scoring details
    hard_filtered_out = Column(Boolean, default=False)
    scoring_method = Column(String(20), default='tfidf')  # 'tfidf' or 'gemini'
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job = relationship('Job', back_populates='scores')
    run = relationship('Run', back_populates='scores')
    
    # Composite unique constraint: one score per job per run
    __table_args__ = (
        UniqueConstraint('job_id', 'run_id', name='uq_job_run_score'),
        Index('idx_score_value', 'score'),
        Index('idx_score_filtered', 'hard_filtered_out'),
    )


class Application(Base):
    """Tracks application status for each job."""
    __tablename__ = 'applications'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('jobs.id'), nullable=False, unique=True)
    status = Column(String(20), default='new')  # new, reviewed, applied, skipped, rejected
    notes = Column(Text, nullable=True)
    applied_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    job = relationship('Job', back_populates='applications')


class ResumeVariant(Base):
    """Tracks generated resume variants for specific jobs."""
    __tablename__ = 'resume_variants'
    
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey('jobs.id'), nullable=False)
    run_id = Column(Integer, ForeignKey('runs.id'), nullable=False)
    resume_json_path = Column(String(1000), nullable=False)  # Path to variant JSON
    resume_pdf_path = Column(String(1000), nullable=False)   # Path to PDF
    tailoring_notes = Column(Text, nullable=True)            # Explanation of changes
    validated_by_gemini = Column(Boolean, default=False)     # If Gemini checked honesty
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    job = relationship('Job', back_populates='resume_variants')
    run = relationship('Run', back_populates='resume_variants')


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, db_path: str = None):
        """Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file. If None, uses default.
        """
        if db_path is None:
            db_path = os.environ.get('DATABASE_PATH', 'data/job_agent.db')
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        self.db_path = db_path
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def create_tables(self):
        """Create all tables if they don't exist."""
        Base.metadata.create_all(self.engine)
        
    def drop_tables(self):
        """Drop all tables. Use with caution!"""
        Base.metadata.drop_all(self.engine)
        
    @contextmanager
    def get_session(self) -> Session:
        """Context manager for database sessions.
        
        Usage:
            with db_manager.get_session() as session:
                job = session.query(Job).first()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_or_create_job(self, session: Session, url: str, **job_data) -> tuple[Job, bool]:
        """Get existing job by URL or create new one.
        
        Args:
            session: SQLAlchemy session
            url: Job URL (unique identifier)
            **job_data: Additional job fields
            
        Returns:
            (job, created) tuple where created is True if job was newly created
        """
        job = session.query(Job).filter(Job.url == url).first()
        
        if job:
            return job, False
        
        job = Job(url=url, **job_data)
        session.add(job)
        session.flush()  # Get the ID without committing
        return job, True
    
    def get_latest_run(self, session: Session) -> Optional[Run]:
        """Get the most recent run."""
        return session.query(Run).order_by(Run.started_at.desc()).first()
    
    def get_jobs_without_scores(self, session: Session, run_id: int) -> list[Job]:
        """Get all jobs that don't have scores for the given run."""
        from sqlalchemy.orm import joinedload
        
        # Get job IDs that already have scores for this run
        scored_job_ids = session.query(JobScore.job_id).filter(
            JobScore.run_id == run_id
        ).subquery()
        
        # Get jobs not in that list
        jobs = session.query(Job).filter(
            ~Job.id.in_(scored_job_ids)
        ).options(joinedload(Job.scores)).all()
        
        return jobs
    
    def get_top_scored_jobs(
        self, 
        session: Session, 
        run_id: int, 
        min_score: int = 0,
        limit: int = None,
        exclude_filtered: bool = True
    ) -> list[tuple[Job, JobScore]]:
        """Get top scored jobs for a run.
        
        Args:
            session: SQLAlchemy session
            run_id: Run ID to filter by
            min_score: Minimum score threshold
            limit: Maximum number of results
            exclude_filtered: If True, exclude hard-filtered jobs
            
        Returns:
            List of (Job, JobScore) tuples ordered by score descending
        """
        query = session.query(Job, JobScore).join(
            JobScore, Job.id == JobScore.job_id
        ).filter(
            JobScore.run_id == run_id,
            JobScore.score >= min_score
        )
        
        if exclude_filtered:
            query = query.filter(JobScore.hard_filtered_out == False)
        
        query = query.order_by(JobScore.score.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()


# Singleton instance for easy import
_db_manager = None

def get_db_manager() -> DatabaseManager:
    """Get or create the global database manager instance."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager
