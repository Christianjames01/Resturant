from django.core.management.base import BaseCommand
from Base_App.models import ItemList, Items
from django.core.files.base import ContentFile

class Command(BaseCommand):
    help = 'Populates the database with sample menu items'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting to populate menu...')

        # Clear existing data
        Items.objects.all().delete()
        ItemList.objects.all().delete()

        # Create Categories for Burger, Pizza, Pasta, Fries
        categories = {
            'Burgers': [
                {'name': 'Classic Beef Burger', 'desc': 'Juicy beef patty with lettuce, tomato, onion, and special sauce', 'price': 12},
                {'name': 'Cheese Burger', 'desc': 'Beef patty with melted cheddar cheese, pickles, and mustard', 'price': 13},
                {'name': 'Bacon Burger', 'desc': 'Beef patty topped with crispy bacon, cheese, and BBQ sauce', 'price': 15},
                {'name': 'Mushroom Swiss Burger', 'desc': 'Beef patty with sautéed mushrooms and Swiss cheese', 'price': 14},
                {'name': 'Chicken Burger', 'desc': 'Grilled chicken breast with mayo, lettuce, and tomato', 'price': 11},
                {'name': 'Veggie Burger', 'desc': 'Plant-based patty with avocado, lettuce, and tomato', 'price': 10},
                {'name': 'Double Burger', 'desc': 'Two beef patties with double cheese and all the fixings', 'price': 18},
            ],
            'Pizza': [
                {'name': 'Margherita Pizza', 'desc': 'Classic pizza with tomato sauce, fresh mozzarella, and basil', 'price': 14},
                {'name': 'Pepperoni Pizza', 'desc': 'Loaded with pepperoni slices and extra cheese', 'price': 16},
                {'name': 'Hawaiian Pizza', 'desc': 'Ham, pineapple, and mozzarella cheese', 'price': 15},
                {'name': 'BBQ Chicken Pizza', 'desc': 'Grilled chicken, BBQ sauce, red onions, and cilantro', 'price': 17},
                {'name': 'Veggie Supreme Pizza', 'desc': 'Bell peppers, mushrooms, onions, olives, and tomatoes', 'price': 15},
                {'name': 'Meat Lovers Pizza', 'desc': 'Pepperoni, sausage, bacon, and ground beef', 'price': 19},
                {'name': 'Four Cheese Pizza', 'desc': 'Mozzarella, parmesan, cheddar, and blue cheese', 'price': 16},
            ],
            'Pasta': [
                {'name': 'Spaghetti Bolognese', 'desc': 'Classic meat sauce with parmesan cheese', 'price': 13},
                {'name': 'Fettuccine Alfredo', 'desc': 'Creamy alfredo sauce with parmesan cheese', 'price': 14},
                {'name': 'Carbonara', 'desc': 'Bacon, egg, parmesan, and black pepper', 'price': 15},
                {'name': 'Penne Arrabbiata', 'desc': 'Spicy tomato sauce with garlic and red chili', 'price': 12},
                {'name': 'Lasagna', 'desc': 'Layers of pasta with meat sauce, ricotta, and mozzarella', 'price': 16},
                {'name': 'Chicken Pesto Pasta', 'desc': 'Grilled chicken with basil pesto and cherry tomatoes', 'price': 15},
                {'name': 'Seafood Pasta', 'desc': 'Mixed seafood in white wine and garlic sauce', 'price': 18},
            ],
            'Fries': [
                {'name': 'Classic Fries', 'desc': 'Crispy golden french fries with salt', 'price': 5},
                {'name': 'Cheese Fries', 'desc': 'Fries topped with melted cheddar cheese sauce', 'price': 7},
                {'name': 'Loaded Fries', 'desc': 'Fries with cheese, bacon bits, and sour cream', 'price': 9},
                {'name': 'Chili Cheese Fries', 'desc': 'Fries topped with chili con carne and cheese', 'price': 10},
                {'name': 'Garlic Parmesan Fries', 'desc': 'Fries tossed with garlic butter and parmesan', 'price': 6},
                {'name': 'Sweet Potato Fries', 'desc': 'Crispy sweet potato fries with honey mustard', 'price': 6},
                {'name': 'Truffle Fries', 'desc': 'Fries with truffle oil and parmesan cheese', 'price': 8},
            ],
            'Drinks': [
                {'name': 'Coca Cola', 'desc': 'Classic Coca Cola soft drink', 'price': 3},
                {'name': 'Sprite', 'desc': 'Lemon-lime flavored soda', 'price': 3},
                {'name': 'Iced Tea', 'desc': 'Freshly brewed iced tea with lemon', 'price': 4},
                {'name': 'Lemonade', 'desc': 'Fresh squeezed lemonade', 'price': 4},
                {'name': 'Milkshake', 'desc': 'Vanilla, chocolate, or strawberry milkshake', 'price': 6},
                {'name': 'Orange Juice', 'desc': 'Freshly squeezed orange juice', 'price': 5},
                {'name': 'Coffee', 'desc': 'Hot or iced coffee', 'price': 4},
            ],
            'Sides': [
                {'name': 'Onion Rings', 'desc': 'Crispy battered onion rings with ranch dip', 'price': 6},
                {'name': 'Mozzarella Sticks', 'desc': 'Fried mozzarella with marinara sauce', 'price': 7},
                {'name': 'Chicken Wings', 'desc': 'Buffalo or BBQ chicken wings (8 pieces)', 'price': 10},
                {'name': 'Garlic Bread', 'desc': 'Toasted bread with garlic butter', 'price': 5},
                {'name': 'Caesar Salad', 'desc': 'Romaine lettuce with Caesar dressing and croutons', 'price': 8},
                {'name': 'Coleslaw', 'desc': 'Fresh cabbage slaw with creamy dressing', 'price': 4},
            ],
        }

        placeholder_image = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'

        for category_name, items in categories.items():
            category = ItemList.objects.create(Category_name=category_name)
            self.stdout.write(f'Created category: {category_name}')

            for item_data in items:
                item = Items.objects.create(
                    Item_name=item_data['name'],
                    description=item_data['desc'],
                    Price=item_data['price'],
                    Category=category
                )
                
                item.Image.save(
                    f'{item_data["name"].lower().replace(" ", "_")}.png',
                    ContentFile(placeholder_image),
                    save=True
                )
                
                self.stdout.write(f'  - Created item: {item_data["name"]}')

        total_categories = ItemList.objects.count()
        total_items = Items.objects.count()
        
        self.stdout.write(self.style.SUCCESS(f'\nSuccessfully created {total_categories} categories and {total_items} items!'))
        self.stdout.write(self.style.SUCCESS('Your restaurant menu is ready with Burgers, Pizza, Pasta, and Fries!'))