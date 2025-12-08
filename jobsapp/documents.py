from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry

from .models import Job


@registry.register_document
class JobDocument(Document):
    """
    Enhanced Elasticsearch document for Job model
    Enables full-text search across job listings
    """
    # Index user information for filtering
    user = fields.ObjectField(properties={
        'id': fields.IntegerField(),
        'email': fields.TextField(),
    })
    
    # Index tags for searching
    tags = fields.NestedField(properties={
        'name': fields.TextField(),
    })
    
    class Index:
        # Name of the Elasticsearch index
        name = "jobs"
        # See Elasticsearch Indices API reference for available settings
        settings = {
            "number_of_shards": 2,
            "number_of_replicas": 1,
            "analysis": {
                "analyzer": {
                    "job_analyzer": {
                        "type": "custom",
                        "tokenizer": "standard",
                        "filter": ["lowercase", "stop", "snowball"]
                    }
                }
            }
        }

    class Django:
        model = Job  # The model associated with this Document

        # The fields of the model you want to be indexed in Elasticsearch
        fields = [
            "id",
            "title",
            "description",
            "location",
            "type",
            "category",
            "company_name",
            "company_description",
            "salary",
            "salary_currency",
            "remote_work",
            "experience_required",
            "benefits",
            "created_at",
            "filled",
        ]

        # Ignore auto updating of Elasticsearch when a model is saved
        # or deleted:
        # ignore_signals = False  # Enable auto-indexing

        # Don't perform an index refresh after every update (overrides global setting):
        auto_refresh = False

        # Paginate the django queryset used to populate the index with the specified size
        # (by default it uses the database driver's default setting)
        queryset_pagination = 500
        
        # Related models that should trigger reindex
        related_models = ['tags.Tag']

    def get_queryset(self):
        """Optimize queryset with select_related"""
        return super(JobDocument, self).get_queryset().select_related('user').prefetch_related('tags')
    
    def get_instances_from_related(self, related_instance):
        """If related_models is set, define how to retrieve the Job instance(s) from the related model."""
        if isinstance(related_instance, Job):
            return related_instance
        # For tags, return all jobs that have this tag
        return related_instance.job_set.all()
