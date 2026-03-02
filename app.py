"""
Streamlit dashboard for JobMatch Resume Tailor.
"""
import streamlit as st
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.db import get_db_manager
from utils.logging_config import get_logger

logger = get_logger()

# Page config
st.set_page_config(
    page_title="JobMatch Resume Tailor",
    page_icon="💼",
    layout="wide"
)

def main():
    """Main dashboard application."""
    
    st.title("💼 JobMatch Resume Tailor")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Navigation")
        page = st.radio(
            "Select page:",
            ["Dashboard", "Jobs", "Applications", "Settings"]
        )
        
        st.markdown("---")
        st.info("**Status:** System ready ✅")
    
    # Main content based on selected page
    if page == "Dashboard":
        show_dashboard()
    elif page == "Jobs":
        show_jobs()
    elif page == "Applications":
        show_applications()
    elif page == "Settings":
        show_settings()


def show_dashboard():
    """Show main dashboard with statistics."""
    st.header("📊 Dashboard")
    
    # Get database statistics
    db = get_db_manager()
    
    try:
        with db.get_session() as session:
            from utils.db import Run, Job, JobScore
            
            total_runs = session.query(Run).count()
            total_jobs = session.query(Job).count()
            total_scores = session.query(JobScore).count()
            
            # Show statistics in columns
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Runs", total_runs)
            
            with col2:
                st.metric("Total Jobs", total_jobs)
            
            with col3:
                st.metric("Jobs Scored", total_scores)
            
            with col4:
                # Get latest run
                latest_run = db.get_latest_run(session)
                if latest_run:
                    st.metric("Latest Run", f"#{latest_run.id}")
                else:
                    st.metric("Latest Run", "N/A")
            
            st.markdown("---")
            
            # Recent activity
            st.subheader("📅 Recent Activity")
            
            if total_runs == 0:
                st.info("No runs yet! Get started by running: `python cli.py fetch`")
            else:
                recent_runs = session.query(Run).order_by(
                    Run.started_at.desc()
                ).limit(5).all()
                
                for run in recent_runs:
                    with st.expander(
                        f"Run #{run.id} - {run.started_at.strftime('%Y-%m-%d %H:%M')} - {run.status}"
                    ):
                        st.write(f"**Status:** {run.status}")
                        st.write(f"**Started:** {run.started_at}")
                        if run.finished_at:
                            st.write(f"**Finished:** {run.finished_at}")
                        st.write(f"**Jobs Fetched:** {run.jobs_fetched}")
                        st.write(f"**Jobs Scored:** {run.jobs_scored}")
    
    except Exception as e:
        st.error(f"Error loading dashboard: {e}")
        st.info("Try initializing the database: `python cli.py init-db`")


def show_jobs():
    """Show jobs list with filtering."""
    st.header("💼 Jobs")
    st.info("Jobs list view coming in Stage 2 - Scoring & Dashboard")
    
    st.markdown("""
    This view will show:
    - Filterable table of jobs
    - Score and reasons
    - Action buttons (generate resume, mark as applied)
    - Job details expansion
    """)


def show_applications():
    """Show application tracking."""
    st.header("📋 Applications")
    st.info("Application tracking coming in Stage 3 - Dashboard Features")
    
    st.markdown("""
    This view will show:
    - Applications by status (new/reviewed/applied/skipped)
    - Generated resumes
    - Application notes
    """)


def show_settings():
    """Show settings and configuration."""
    st.header("⚙️ Settings")
    
    st.subheader("Configuration Files")
    
    st.code("""
    Edit your preferences:
    - config/profile.yaml - Job preferences and scoring
    - .env - Environment variables
    - resume/base_resume.json - Your base resume
    """, language="text")
    
    st.markdown("---")
    
    st.subheader("Quick Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🗄️ Initialize Database"):
            try:
                db = get_db_manager()
                db.create_tables()
                st.success("Database initialized!")
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        if st.button("📊 Show Database Stats"):
            st.code("""
            Run: python cli.py stats
            """, language="bash")


if __name__ == "__main__":
    main()
