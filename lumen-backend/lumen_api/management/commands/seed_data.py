from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from lumen_api.models import Category, Product, Review, Address, Order, OrderItem


CATEGORIES = [
    ("apparel", "Apparel"),
    ("footwear", "Footwear"),
    ("accessories", "Accessories"),
    ("home", "Home Goods"),
]

PRODUCTS = [
    dict(name="Wool Overshirt", category="apparel", price=128, sale_price=None, rating=4.6,
         stock=14, colors=["Moss", "Ink", "Sand"], sizes=["S", "M", "L", "XL"], oos_sizes=["XL"],
         desc="A dense double-face wool overshirt cut for layering. Structured shoulder, dropped hem, corozo buttons."),
    dict(name="Canvas Field Jacket", category="apparel", price=168, sale_price=134, rating=4.8,
         stock=6, colors=["Ink", "Clay"], sizes=["S", "M", "L"], oos_sizes=[],
         desc="Waxed canvas field jacket with corduroy collar. Built to weather in, not wear out."),
    dict(name="Ribbed Merino Tee", category="apparel", price=58, sale_price=None, rating=4.4,
         stock=40, colors=["Ivory", "Ink", "Moss"], sizes=["XS", "S", "M", "L", "XL"], oos_sizes=[],
         desc="17.5 micron merino, rib-knit for structure without bulk. Runs true to size."),
    dict(name="Selvedge Straight Jean", category="apparel", price=148, sale_price=None, rating=4.7,
         stock=22, colors=["Indigo", "Black"], sizes=["28", "30", "32", "34", "36"], oos_sizes=["28"],
         desc="14oz Japanese selvedge denim, straight through the leg, chain-stitched hem."),
    dict(name="Leather Chelsea Boot", category="footwear", price=265, sale_price=None, rating=4.9,
         stock=9, colors=["Chestnut", "Black"], sizes=["8", "9", "10", "11", "12"], oos_sizes=["12"],
         desc="Full-grain leather Chelsea boot on a Goodyear-welted sole. Resoleable for life."),
    dict(name="Suede Desert Boot", category="footwear", price=188, sale_price=150, rating=4.5,
         stock=17, colors=["Sand", "Grey"], sizes=["8", "9", "10", "11"], oos_sizes=[],
         desc="Crepe-soled desert boot in soft suede. The one boot that goes with everything."),
    dict(name="Canvas Low-Top Sneaker", category="footwear", price=98, sale_price=None, rating=4.3,
         stock=31, colors=["Ivory", "Ink"], sizes=["8", "9", "10", "11", "12"], oos_sizes=[],
         desc="Vulcanised canvas sneaker with a natural rubber sole. Breaks in fast."),
    dict(name="Full-Grain Weekender", category="accessories", price=245, sale_price=None, rating=4.8,
         stock=5, colors=["Chestnut"], sizes=["One Size"], oos_sizes=[],
         desc="A 48-hour bag in vegetable-tanned leather, brass hardware, cotton canvas lining."),
    dict(name="Wool Melton Scarf", category="accessories", price=68, sale_price=None, rating=4.6,
         stock=0, colors=["Charcoal", "Moss"], sizes=["One Size"], oos_sizes=["One Size"],
         desc="Heavyweight melton wool scarf, whip-stitched edge, cut long for wrapping."),
    dict(name="Brass & Leather Belt", category="accessories", price=78, sale_price=None, rating=4.7,
         stock=26, colors=["Chestnut", "Black"], sizes=["30", "32", "34", "36"], oos_sizes=[],
         desc="Solid brass roller buckle on a bridle-leather strap, hand-cut and edge-burnished."),
    dict(name="Linen Table Runner", category="home", price=52, sale_price=None, rating=4.5,
         stock=38, colors=["Sand", "Sage"], sizes=["One Size"], oos_sizes=[],
         desc="Stone-washed European linen, mitred corners, softens with every wash."),
    dict(name="Ceramic Pour-Over Set", category="home", price=86, sale_price=69, rating=4.9,
         stock=12, colors=["Ivory", "Slate"], sizes=["One Size"], oos_sizes=[],
         desc="Hand-glazed stoneware pour-over dripper and carafe, holds 4 cups."),
]

REVIEWS = [
    ("J. Alvarez", 5, "Fit is exactly as described and the fabric feels like it will outlast me."),
    ("R. Okafor", 4, "Great piece, sizing runs slightly generous — consider going down one size."),
    ("M. Chen", 5, "Shipping was fast and the packaging alone felt premium."),
]


class Command(BaseCommand):
    help = "Seed the SQLite database with LUMEN demo data (categories, products, reviews, a demo user, and orders)."

    def handle(self, *args, **options):
        cat_objs = {}
        for slug, name in CATEGORIES:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            cat_objs[slug] = cat
        self.stdout.write(self.style.SUCCESS(f"Categories ready: {len(cat_objs)}"))

        product_objs = []
        for p in PRODUCTS:
            obj, created = Product.objects.get_or_create(
                name=p["name"],
                defaults=dict(
                    category=cat_objs[p["category"]],
                    price=p["price"],
                    sale_price=p["sale_price"],
                    rating=p["rating"],
                    stock=p["stock"],
                    colors=p["colors"],
                    sizes=p["sizes"],
                    oos_sizes=p["oos_sizes"],
                    description=p["desc"],
                ),
            )
            product_objs.append(obj)
            if created:
                for author, stars, text in REVIEWS:
                    Review.objects.create(product=obj, author_name=author, stars=stars, text=text)
        self.stdout.write(self.style.SUCCESS(f"Products ready: {len(product_objs)}"))

        demo_user, created = User.objects.get_or_create(
            username="demo", defaults={"email": "demo@lumen.test"}
        )
        if created:
            demo_user.set_password("demo1234")
            demo_user.save()
            self.stdout.write(self.style.SUCCESS("Demo user created (username: demo / password: demo1234)"))

        address, _ = Address.objects.get_or_create(
            user=demo_user,
            full_name="Jordan Ellis",
            defaults=dict(line1="123 Market Street", city="Coimbatore", postal_code="641001", is_default=True),
        )

        demo_orders = [
            ("LM10234", "delivered", 214.00, [("Canvas Field Jacket", "Ink", "M", 1, 134.00),
                                               ("Ribbed Merino Tee", "Moss", "M", 1, 58.00)]),
            ("LM10298", "transit", 265.00, [("Leather Chelsea Boot", "Chestnut", "9", 1, 265.00)]),
            ("LM10311", "processing", 126.00, [("Brass & Leather Belt", "Chestnut", "34", 1, 78.00),
                                                ("Ceramic Pour-Over Set", "Ivory", "One Size", 1, 69.00)]),
        ]
        by_name = {p.name: p for p in product_objs}
        for number, status, total, items in demo_orders:
            order, created = Order.objects.get_or_create(
                order_number=number,
                defaults=dict(user=demo_user, status=status, total=total, shipping_address=address),
            )
            if created:
                for name, color, size, qty, unit_price in items:
                    OrderItem.objects.create(
                        order=order, product=by_name.get(name), color=color, size=size,
                        quantity=qty, unit_price=unit_price,
                    )
        self.stdout.write(self.style.SUCCESS("Demo orders ready: LM10234, LM10298, LM10311"))
        self.stdout.write(self.style.SUCCESS("Seeding complete."))
