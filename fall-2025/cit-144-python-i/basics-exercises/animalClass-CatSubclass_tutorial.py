"""
Python Class Inheritance Demonstration

This program shows how superclasses (parent classes) and subclasses (child classes)
work in Python, including method inheritance, overriding, and the super() function.
"""

class Animal:
    """
    SUPERCLASS (Parent Class)
    
    This is the base class that defines common attributes and behaviors
    that all animals share. Subclasses will inherit these automatically.
    """
    
    def __init__(self, name, age):
        """
        Constructor method - runs when creating a new Animal instance.
        The subclasses can use super().__init__() to call this.
        """
        self.name = name
        self.age = age
        print(f"Animal.__init__ called for {name}")
    
    def speak(self):
        """
        A general method that subclasses will OVERRIDE with specific behavior.
        This provides a default implementation.
        """
        return f"{self.name} makes a sound"
    
    def info(self):
        """
        A method that subclasses INHERIT and can use without redefining.
        """
        return f"{self.name} is {self.age} years old"


class Dog(Animal):
    """
    SUBCLASS (Child Class)
    
    Dog inherits from Animal (syntax: class Dog(Animal))
    This means Dog automatically gets all of Animal's methods and attributes.
    """
    
    def __init__(self, name, age, breed):
        """
        Dog's constructor adds a new attribute (breed) while still using
        Animal's initialization for name and age via super().__init__()
        
        super() gives us access to the parent class methods.
        """
        super().__init__(name, age)  # Call Animal's __init__
        self.breed = breed
        print(f"Dog.__init__ called, breed: {breed}")
    
    def speak(self):
        """
        METHOD OVERRIDING: Dog provides its own implementation of speak()
        This replaces Animal's version when called on a Dog instance.
        """
        return f"{self.name} barks: Woof!"
    
    def fetch(self):
        """
        NEW METHOD: Dogs can have methods that don't exist in Animal.
        Only Dog instances can use this method.
        """
        return f"{self.name} fetches the ball!"


class Cat(Animal):
    """
    Another subclass of Animal with different behavior.
    """
    
    def __init__(self, name, age, indoor):
        super().__init__(name, age)
        self.indoor = indoor
    
    def speak(self):
        """Override speak() with cat-specific behavior"""
        return f"{self.name} meows: Meow!"
    
    def info(self):
        """
        EXTENDING PARENT METHODS: We can call the parent's version
        using super() and then add extra functionality.
        """
        base_info = super().info()  # Get Animal's info
        location = "indoor" if self.indoor else "outdoor"
        return f"{base_info} and is an {location} cat"


# ============= DEMONSTRATION =============

print("=== Creating Instances ===\n")

# Create a Dog - notice both Animal.__init__ and Dog.__init__ run
dog = Dog("Buddy", 3, "Golden Retriever")
print()

# Create a Cat
cat = Cat("Whiskers", 5, True)
print()

print("\n=== Using Inherited Methods ===\n")

# info() is inherited from Animal - both can use it
print(dog.info())  # Uses Animal's info() method
print(cat.info())  # Uses Cat's overridden info() method
print()

print("\n=== Method Overriding ===\n")

# speak() is overridden in both subclasses
print(dog.speak())  # Dog's version
print(cat.speak())  # Cat's version
print()

print("\n=== Subclass-Specific Methods ===\n")

# fetch() only exists in Dog, not in Animal or Cat
print(dog.fetch())
# cat.fetch() would cause an error!
print()

print("\n=== Checking Inheritance ===\n")

# isinstance() checks if an object is an instance of a class
print(f"dog is a Dog: {isinstance(dog, Dog)}")
print(f"dog is an Animal: {isinstance(dog, Animal)}")  # True! Dog IS an Animal
print(f"dog is a Cat: {isinstance(dog, Cat)}")  # False
print()

# issubclass() checks class relationships
print(f"Dog is subclass of Animal: {issubclass(Dog, Animal)}")
print(f"Cat is subclass of Animal: {issubclass(Cat, Animal)}")