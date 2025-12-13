from django.core.management.base import BaseCommand
from Base_App.models import ItemList, Items
from django.core.files.base import ContentFile
import os
from pathlib import Path

class Command(BaseCommand):
    help = 'Populates the database with sample menu items'

    def create_placeholder_image(self, width=600, height=400, color='blue', text=''):
        """Create a simple colored placeholder image"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import io
            
            # Create image with color
            colors = {
                'blue': (70, 130, 180),
                'red': (220, 20, 60),
                'green': (34, 139, 34),
                'orange': (255, 140, 0),
                'purple': (147, 112, 219),
                'brown': (139, 69, 19),
            }
            
            img = Image.new('RGB', (width, height), colors.get(color, (100, 100, 100)))
            draw = ImageDraw.Draw(img)
            
            # Add text
            try:
                font = ImageFont.truetype("arial.ttf", 40)
            except:
                font = ImageFont.load_default()
            
            # Calculate text position
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            position = ((width - text_width) // 2, (height - text_height) // 2)
            
            # Draw white text with black outline
            outline_range = 2
            for adj_x in range(-outline_range, outline_range + 1):
                for adj_y in range(-outline_range, outline_range + 1):
                    draw.text((position[0] + adj_x, position[1] + adj_y), text, font=font, fill='black')
            draw.text(position, text, font=font, fill='white')
            
            # Save to bytes
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=85)
            return buffer.getvalue()
            
        except ImportError:
            self.stdout.write(self.style.WARNING('Pillow not installed. Using basic placeholder.'))
            # Return minimal valid JPEG
            return b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xff\xd9'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('╔════════════════════════════════════════════════════════╗'))
        self.stdout.write(self.style.SUCCESS('║     Starting to populate menu with images...          ║'))
        self.stdout.write(self.style.SUCCESS('╚════════════════════════════════════════════════════════╝\n'))

        # Check if Pillow is installed
        try:
            from PIL import Image
            pillow_installed = True
            self.stdout.write(self.style.SUCCESS('✓ Pillow is installed - creating colorful images'))
        except ImportError:
            pillow_installed = False
            self.stdout.write(self.style.WARNING('! Pillow not installed - using basic placeholders'))
            self.stdout.write('  Install with: pip install Pillow\n')

        # Clear existing data
        Items.objects.all().delete()
        ItemList.objects.all().delete()

        # Image colors for different categories
        category_colors = {
            'Burgers': 'red',
            'Pizza': 'orange',
            'Pasta': 'brown',
            'Fries': 'orange',
            'Drinks': 'blue',
            'Sides': 'green',
        }

        # Create Categories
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

        total_items_created = 0

        for category_name, items in categories.items():
            category = ItemList.objects.create(Category_name=category_name)
            self.stdout.write(self.style.SUCCESS(f'\n📁 Category: {category_name}'))
            self.stdout.write('─' * 60)

            color = category_colors.get(category_name, 'blue')

            for item_data in items:
                # Create the item
                item = Items.objects.create(
                    Item_name=item_data['name'],
                    description=item_data['desc'],
                    Price=item_data['price'],
                    Category=category
                )
                
                # Create and save placeholder image
                self.stdout.write(f'  Creating image for: {item_data["name"]}... ', ending='')
                
                if pillow_installed:
                    image_data = self.create_placeholder_image(
                        width=600, 
                        height=400, 
                        color=color,
                        text=item_data['name']
                    )
                else:
                    image_data = self.create_placeholder_image()
                
                item.Image.save(
                    f'{item_data["name"].lower().replace(" ", "_")}.jpg',
                    ContentFile(image_data),
                    save=True
                )
                
                total_items_created += 1
                self.stdout.write(self.style.SUCCESS('✓'))
                self.stdout.write(f'  💰 {item_data["name"]} - ${item_data["price"]}')

        total_categories = ItemList.objects.count()
       