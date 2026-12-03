from .models import Food

ROWS = [
("Idli","Breakfast",146,4,30,.7,1.5),
("Plain dosa","Breakfast",168,4,29,3.7,1.2),
("Masala dosa","Breakfast",190,4,28,6.5,2),
("Chapati","Main course",297,9,52,7.5,7),
("Cooked white rice","Main course",130,2.7,28.2,.3,.4),
("Dal","Main course",116,7.5,18,2.5,5),
("Paneer","Dairy",265,18.3,1.2,20.8,0),
("Boiled potato","Vegetables",87,1.9,20.1,.1,1.8),
("Banana","Fruits",89,1.1,22.8,.3,2.6),
("Apple","Fruits",52,.3,13.8,.2,2.4),
("Boiled egg","Protein",155,12.6,1.1,10.6,0),
("Milk","Dairy",61,3.2,4.8,3.3,0),
("Peanuts","Nuts",567,25.8,16.1,49.2,8.5),
("Chickpeas cooked","Pulses",164,8.9,27.4,2.6,7.6),
("Samosa","Snacks",262,5,31,13,3),
("Vegetable biryani","Main course",150,3.5,25,4,2),
("Tomato","Vegetables",18,.9,3.9,.2,1.2),
("Spinach","Vegetables",23,2.9,3.6,.4,2.2),
]
def seed_foods(db):
    for name,cat,kcal,protein,carbs,fat,fibre in ROWS:
        if not db.query(Food).filter(Food.name.ilike(name)).first():
            db.add(Food(name=name,category=cat,calories=kcal,protein=protein,
                         carbohydrates=carbs,fat=fat,fibre=fibre,
                         source="Illustrative starter dataset"))
    db.commit()
