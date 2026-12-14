from django.views.generic.list import MultipleObjectMixin


class DataMixin(MultipleObjectMixin):
    """Примесь для классовых представлений: заголовок, пагинация, контекст."""

    title = None
    paginate_by = 5

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.title:
            context["title"] = self.title
        return context
