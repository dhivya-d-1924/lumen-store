import re
from decimal import Decimal

from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny

from .models import Category, Product, Order, Address, WishlistItem, ChatMessage
from .serializers import (
    CategorySerializer, ProductSerializer, OrderSerializer,
    AddressSerializer, WishlistItemSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/products/?category=footwear&max_price=200&size=M&sort=price-asc
    """
    serializer_class = ProductSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = Product.objects.select_related("category").prefetch_related("reviews").all()
        category = self.request.query_params.get("category")
        max_price = self.request.query_params.get("max_price")
        size = self.request.query_params.get("size")
        sort = self.request.query_params.get("sort")

        if category:
            qs = qs.filter(category__slug=category)
        if max_price:
            qs = qs.filter(price__lte=Decimal(max_price))
        qs = list(qs)
        if size:
            qs = [p for p in qs if size in (p.sizes or [])]
        if sort == "price-asc":
            qs = sorted(qs, key=lambda p: p.current_price)
        elif sort == "price-desc":
            qs = sorted(qs, key=lambda p: p.current_price, reverse=True)
        elif sort == "rating":
            qs = sorted(qs, key=lambda p: p.rating, reverse=True)
        return qs


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items")


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WishlistViewSet(viewsets.ModelViewSet):
    serializer_class = WishlistItemSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return WishlistItem.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


ORDER_ID_RE = re.compile(r"\b(LM ?\d{4,6}|\d{4,6})\b", re.IGNORECASE)
PRICE_CEILING_RE = re.compile(r"under\s*\$?(\d+)|below\s*\$?(\d+)", re.IGNORECASE)
PRODUCT_KEYWORDS = ["shoe", "boot", "sneaker", "jacket", "shirt", "tee", "jean",
                    "denim", "scarf", "belt", "bag", "linen", "ceramic"]


@api_view(["POST"])
@permission_classes([AllowAny])
def chat(request):
    session_id = request.data.get("session_id", "anonymous")
    text = (request.data.get("message") or "").strip()
    lower = text.lower()

    ChatMessage.objects.create(session_id=session_id, role="user", text=text)

    def reply(msg, intent="", extra=None):
        ChatMessage.objects.create(session_id=session_id, role="bot", text=msg, matched_intent=intent)
        payload = {"text": msg, "intent": intent}
        if extra:
            payload.update(extra)
        return Response(payload)

    if "shipping" in lower:
        return reply(
            "Standard shipping is free on orders over $150 (5-7 business days). "
            "Express shipping is $18 (2-3 business days).",
            intent="shipping",
        )

    if "return" in lower:
        return reply(
            "You can return any unworn item within 30 days of delivery for a full refund. "
            "Start a return from My Account -> Order History.",
            intent="returns",
        )

    order_match = ORDER_ID_RE.search(text)
    if "order" in lower or order_match:
        if order_match:
            order_id = order_match.group(0).upper().replace(" ", "")
            if not order_id.startswith("LM"):
                order_id = "LM" + order_id
            order = Order.objects.filter(order_number=order_id).first()
            if order:
                status_text = {
                    "delivered": "has been delivered",
                    "transit": "is in transit and on its way",
                    "processing": "is being processed and will ship soon",
                }[order.status]
                return reply(
                    f"Order #{order.order_number} {status_text}. Total: ${order.total}.",
                    intent="order_status",
                )
            return reply(f"I couldn't find an order matching \"{order_id}\".", intent="order_not_found")
        return reply("Sure — what's your order number? e.g. LM10234", intent="order_ask_id")

    ceiling_match = PRICE_CEILING_RE.search(lower)
    if any(k in lower for k in PRODUCT_KEYWORDS):
        qs = Product.objects.all()
        if ceiling_match:
            ceiling = Decimal(ceiling_match.group(1) or ceiling_match.group(2))
            qs = [p for p in qs if p.current_price <= ceiling]
        else:
            qs = list(qs)
        products = ProductSerializer(qs[:3], many=True).data
        return reply("Here's what I found:", intent="product_search", extra={"products": products})

    if any(k in lower for k in ["human", "agent", "support"]):
        return reply("Connecting you to support...", intent="escalate", extra={"escalate": True})

    return reply(
        "I didn't quite catch that — try asking about an order, shipping, returns, or a product.",
        intent="fallback",
    )
