"""
Abstract base class for job collectors.
Defines the interface that all job scrapers must implement.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any


@dataclass
class JobPosting:
    """Standardized job posting data structure."""
    
    # Required fields
    title: str
    company: str
    url: str
    source: str  # 'indeed', 'linkedin', etc.
    
    # Optional fields
    location: Optional[str] = None
    is_remote: bool = False
    description: Optional[str] = None
    posted_date: Optional[datetime] = None
    external_id: Optional[str] = None
    
    # Additional metadata
    raw_data: Optional[Dict[str, Any]] = None  # Original data from source
    
    def __post_init__(self):
        """Validate and clean data after initialization."""
        # Ensure required fields are not empty
        if not self.title or not self.title.strip():
            raise ValueError("Job title cannot be empty")
        if not self.company or not self.company.strip():
            raise ValueError("Company name cannot be empty")
        if not self.url or not self.url.strip():
            raise ValueError("Job URL cannot be empty")
        
        # Clean strings
        self.title = self.title.strip()
        self.company = self.company.strip()
        self.url = self.url.strip()
        
        if self.location:
            self.location = self.location.strip()
        
        # Detect remote from location if not explicitly set
        if self.location and not self.is_remote:
            location_lower = self.location.lower()
            if any(keyword in location_lower for keyword in ['remote', 'anywhere', 'work from home']):
                self.is_remote = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database storage."""
        return {
            'title': self.title,
            'company': self.company,
            'url': self.url,
            'source': self.source,
            'location': self.location,
            'is_remote': self.is_remote,
            'description': self.description,
            'posted_date': self.posted_date,
            'external_id': self.external_id
        }


@dataclass
class CollectorConfig:
    """Configuration for job collectors."""
    
    search_terms: List[str]
    locations: List[str]
    results_wanted: int = 50
    hours_old: Optional[int] = 168  # Last week by default
    remote_only: bool = False
    job_types: List[str] = None  # ['fulltime', 'parttime', 'internship']
    distance: int = 50  # Distance in miles
    is_remote: bool = False  # Filter for remote jobs only
    linkedin_fetch_description: bool = False  # Slower but more details
    
    def __post_init__(self):
        """Set defaults for optional fields."""
        if self.job_types is None:
            self.job_types = ['fulltime', 'internship']


class BaseCollector(ABC):
    """Abstract base class for job collectors."""
    
    def __init__(self, source_name: str):
        """Initialize collector.
        
        Args:
            source_name: Name of the job source (e.g., 'indeed', 'linkedin')
        """
        self.source_name = source_name
    
    @abstractmethod
    def fetch_jobs(self, config: CollectorConfig) -> List[JobPosting]:
        """Fetch jobs from the source.
        
        Args:
            config: Collector configuration
            
        Returns:
            List of JobPosting objects
            
        Raises:
            CollectorError: If fetching fails
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the collector is available and working.
        
        Returns:
            True if collector can be used, False otherwise
        """
        pass
    
    def get_source_name(self) -> str:
        """Get the name of this job source."""
        return self.source_name
    
    def _clean_description(self, description: str) -> str:
        """Clean and normalize job description text.
        
        Args:
            description: Raw description text
            
        Returns:
            Cleaned description
        """
        if not description:
            return ""
        
        # Remove excessive whitespace
        import re
        description = re.sub(r'\s+', ' ', description)
        
        # Remove HTML tags if present
        description = re.sub(r'<[^>]+>', '', description)
        
        # Remove excessive newlines
        description = re.sub(r'\n\s*\n', '\n\n', description)
        
        return description.strip()
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse various date formats to datetime.
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            datetime object or None if parsing fails
        """
        if not date_str:
            return None
        
        from dateutil import parser
        
        try:
            return parser.parse(date_str)
        except (ValueError, TypeError):
            return None


class CollectorError(Exception):
    """Exception raised when job collection fails."""
    
    def __init__(self, source: str, message: str, original_error: Exception = None):
        """Initialize collector error.
        
        Args:
            source: Name of the job source
            message: Error message
            original_error: Original exception that caused this error
        """
        self.source = source
        self.original_error = original_error
        super().__init__(f"[{source}] {message}")


class CollectorRegistry:
    """Registry for managing multiple job collectors."""
    
    def __init__(self):
        """Initialize empty registry."""
        self._collectors: Dict[str, BaseCollector] = {}
    
    def register(self, collector: BaseCollector):
        """Register a collector.
        
        Args:
            collector: Collector instance to register
        """
        source_name = collector.get_source_name()
        self._collectors[source_name] = collector
    
    def get(self, source_name: str) -> Optional[BaseCollector]:
        """Get a collector by name.
        
        Args:
            source_name: Name of the source
            
        Returns:
            Collector instance or None if not found
        """
        return self._collectors.get(source_name)
    
    def get_all(self) -> List[BaseCollector]:
        """Get all registered collectors."""
        return list(self._collectors.values())
    
    def get_available(self) -> List[BaseCollector]:
        """Get all available (working) collectors."""
        return [c for c in self._collectors.values() if c.is_available()]
    
    def list_sources(self) -> List[str]:
        """List names of all registered sources."""
        return list(self._collectors.keys())


# Global registry instance
_registry = CollectorRegistry()

def get_collector_registry() -> CollectorRegistry:
    """Get the global collector registry."""
    return _registry
