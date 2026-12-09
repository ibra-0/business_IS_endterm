from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.serializers import CharField, ModelSerializer

from accounts.permissions import IsReader
from library.models import Loan


class LoanSerializer(ModelSerializer):
    status = CharField(read_only=True)
    title = CharField(source="book.title", read_only=True)

    class Meta:
        model = Loan
        fields = ["id", "book", "title", "borrowed_on", "due_date", "returned_on", "status", "renewal_count"]


class ReaderLoanDetail(RetrieveAPIView):
    permission_classes = [IsReader]
    serializer_class = LoanSerializer

    def get_queryset(self):
        return Loan.objects.filter(reader=self.request.user).select_related("book")


class ReaderLoanList(ListAPIView):
    permission_classes = [IsReader]
    serializer_class = LoanSerializer

    def get_queryset(self):
        return Loan.objects.filter(
            reader=self.request.user, returned_on__isnull=True
        ).select_related("book").order_by("due_date", "pk")
