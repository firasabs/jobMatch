"""
Mock collector for testing when JobSpy is not working.
This generates sample job data so you can test the rest of the system.
"""
from typing import List
from datetime import datetime, timedelta
import random

from .base import BaseCollector, JobPosting, CollectorConfig


class MockCollector(BaseCollector):
    """Mock collector that generates sample jobs for testing."""
    
    SAMPLE_COMPANIES = [
        "Tech Corp", "Startup Inc", "Innovation Labs", "Digital Solutions",
        "Cloud Systems", "Data Analytics Co", "Software House", "DevOps Ltd"
    ]
    
    SAMPLE_TITLES = [
        "Backend Developer", "Software Engineer", "Python Developer",
        "Junior Developer", "Full Stack Developer", "DevOps Engineer",
        "QA Automation Engineer", "Data Engineer"
    ]
    
    SAMPLE_LOCATIONS = [
        "Tel Aviv, Israel", "Herzliya, Israel", "Remote", 
        "Jerusalem, Israel", "Haifa, Israel", "Be'er Sheva, Israel"
    ]
    
    SAMPLE_SKILLS = [
        "Python", "Java", "JavaScript", "SQL", "Docker", "Kubernetes",
        "AWS", "Azure", "PostgreSQL", "MongoDB", "REST API", "Git",
        "Linux", "CI/CD", "React", "Node.js", ".NET", "C#"
    ]
    
    def __init__(self, source_name: str = 'mock'):
        """Initialize mock collector."""
        super().__init__(source_name)
    
    def is_available(self) -> bool:
        """Mock collector is always available."""
        return True
    
    def fetch_jobs(self, config: CollectorConfig) -> List[JobPosting]:
        """Generate mock jobs based on configuration.
        
        Args:
            config: Collector configuration
            
        Returns:
            List of mock JobPosting objects
        """
        jobs = []
        
        # Generate jobs based on search terms and locations
        for search_term in config.search_terms:
            for location in config.locations:
                # Generate 3-8 jobs per combination
                num_jobs = random.randint(3, 8)
                
                for i in range(num_jobs):
                    job = self._generate_mock_job(search_term, location, i)
                    jobs.append(job)
        
        # Limit to results_wanted
        jobs = jobs[:config.results_wanted]
        
        return jobs
    
    def _generate_mock_job(self, search_term: str, location: str, index: int) -> JobPosting:
        """Generate a single mock job.
        
        Args:
            search_term: Search term from config
            location: Location from config
            index: Job index for uniqueness
            
        Returns:
            Mock JobPosting
        """
        # Pick random company and title
        company = random.choice(self.SAMPLE_COMPANIES)
        
        # Try to match title to search term
        if 'backend' in search_term.lower():
            title = "Backend Developer"
        elif 'python' in search_term.lower():
            title = "Python Developer"
        elif 'devops' in search_term.lower():
            title = "DevOps Engineer"
        else:
            title = random.choice(self.SAMPLE_TITLES)
        
        # Adjust location
        if 'remote' in location.lower():
            job_location = "Remote"
            is_remote = True
        else:
            job_location = location if location in self.SAMPLE_LOCATIONS else random.choice(self.SAMPLE_LOCATIONS)
            is_remote = random.random() > 0.7  # 30% chance of remote
        
        # Generate description
        required_skills = random.sample(self.SAMPLE_SKILLS, k=random.randint(3, 6))
        nice_to_have = random.sample(self.SAMPLE_SKILLS, k=random.randint(2, 4))
        
        description = f"""
We are looking for a talented {title} to join our team at {company}.

Requirements:
- {random.randint(0, 3)} years of experience in software development
- Strong knowledge of {', '.join(required_skills[:3])}
- Experience with {', '.join(required_skills[3:])}

Nice to have:
- {', '.join(nice_to_have)}

Responsibilities:
- Design and implement scalable solutions
- Collaborate with cross-functional teams
- Write clean, maintainable code
- Participate in code reviews
- Contribute to technical documentation

We offer:
- Competitive salary
- {'Remote work options' if is_remote else 'Modern office environment'}
- Professional development opportunities
- Great team culture
        """.strip()
        
        # Generate URL
        url = f"https://mock-jobs.example.com/{company.lower().replace(' ', '-')}-{title.lower().replace(' ', '-')}-{index}"
        
        # Generate posted date (last 7 days)
        days_ago = random.randint(0, 7)
        posted_date = datetime.now() - timedelta(days=days_ago)
        
        return JobPosting(
            title=title,
            company=company,
            url=url,
            source=self.source_name,
            location=job_location,
            is_remote=is_remote,
            description=description,
            posted_date=posted_date,
            external_id=f"mock-{index}"
        )


def enable_mock_mode():
    """Enable mock mode by registering mock collector.
    
    Usage:
        from collectors.mock_collector import enable_mock_mode
        enable_mock_mode()
        # Now use MultiSourceCollector normally, it will use mock data
    """
    from .base import get_collector_registry
    
    registry = get_collector_registry()
    
    # Register mock collectors for each source
    for source in ['indeed', 'linkedin', 'glassdoor']:
        mock = MockCollector(source)
        registry.register(mock)
    
    print("✅ Mock mode enabled - using sample data instead of real job sites")
