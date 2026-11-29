from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import ExpenseForm
from .models import Expense
from .service import calculate_mpesa_charge, convert_to_usd


def register(request):
    """Handles new user registration and logs the user in immediately."""
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("expense-list")
    else:
        form = UserCreationForm()
    return render(request, "registration/register.html", {"form": form})


class ExpenseListView(LoginRequiredMixin, ListView):
    """Displays the authenticated user's expense dashboard and summary metrics."""

    model = Expense
    template_name = "tracker/expense_list.html"
    context_object_name = "expenses"

    def get_queryset(self):
        return (
            Expense.objects.filter(user=self.request.user)
            .select_related("category")
            .order_by("-date")
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_expenses = self.object_list

        totals = user_expenses.aggregate(
            total_usd=Sum("converted_amount_usd"),
            total_fees=Sum("mpesa_charge"),
        )
        total_usd = totals["total_usd"] or 0
        total_fees = totals["total_fees"] or 0

        top_cat = (
            user_expenses.order_by()
            .values("category__name")
            .annotate(cat_total=Sum("converted_amount_usd"))
            .order_by("-cat_total")
            .first()
        )

        context["total_usd"] = round(total_usd, 2)
        context["total_mpesa_fees"] = round(total_fees, 2)
        context["total_count"] = user_expenses.count()
        context["top_category"] = (
            top_cat["category__name"] if top_cat and top_cat["category__name"] else "N/A"
        )
        return context


class ExpenseConversionMixin:
    """Calculates M-Pesa transaction fees and converts the total cost to USD."""

    def _apply_conversions(self, expense):
        fee = calculate_mpesa_charge(
            expense.amount, expense.currency, expense.mpesa_type
        )
        expense.mpesa_charge = fee
        total_local = expense.amount + fee
        converted, rate = convert_to_usd(total_local, expense.currency)
        expense.converted_amount_usd = converted
        expense.exchange_rate = rate


class ExpenseCreateView(LoginRequiredMixin, ExpenseConversionMixin, CreateView):
    """Creates a new expense for the logged-in user."""

    model = Expense
    form_class = ExpenseForm
    template_name = "tracker/expense_form.html"
    success_url = reverse_lazy("expense-list")

    def form_valid(self, form):
        form.instance.user = self.request.user
        self._apply_conversions(form.instance)
        return super().form_valid(form)


class ExpenseUpdateView(LoginRequiredMixin, ExpenseConversionMixin, UpdateView):
    """Updates an existing expense owned by the logged-in user."""

    model = Expense
    form_class = ExpenseForm
    template_name = "tracker/expense_form.html"
    success_url = reverse_lazy("expense-list")

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)

    def form_valid(self, form):
        if any(field in form.changed_data for field in ("amount", "currency", "mpesa_type")):
            self._apply_conversions(form.instance)
        return super().form_valid(form)


class ExpenseDeleteView(LoginRequiredMixin, DeleteView):
    """Deletes an existing expense owned by the logged-in user."""

    model = Expense
    template_name = "tracker/expense_confirm_delete.html"
    success_url = reverse_lazy("expense-list")

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)
