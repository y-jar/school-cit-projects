.

---

# Module 4: Abstract Classes & Interfaces

## 1. Why These Concepts Matter

While **Inheritance** and **Virtual Methods** are powerful, they have two significant weaknesses:

1. **Optional Overriding:** Virtual methods _can_ be overridden, but they don't _have_ to be. If you forget to override a method in a child class, it will run the parent's "generic" code, often resulting in "garbage" output or `0` values that are hard to debug.
    
2. **Generic Instantiation:** You can create an instance of a base class (like `new Vehicle()`). In a real program, a "generic vehicle" is often useless-you usually need a specific _Car_ or _Truck_.
    

### The Solutions

- **Abstract Classes:** Act as a **template**. You cannot create an instance of them (`new Shape()` will fail). They **enforce** a contract: child classes _must_ implement specific methods.
    
- **Interfaces:** Define **capabilities** across unrelated classes. For example, a `Dog`, a `Car`, and a `Shirt` can all implement an `IWashable` interface, even though they don't share a base class.
    

---

## 2. Abstract Classes: The Enforced Contract

An **Abstract Class** is a concept, not a specific thing. It allows you to define properties and methods that every child _must_ have without providing the math for them in the parent.

### The Problem (Non-Abstract)

In the code below, the `Circle` "works" (compiles), but because it forgot to override the methods, the area will always be `0`.

C#

```C#
public class Shape {
    public virtual double CalculateArea() => 0; // Logic makes no sense here
}

public class Circle : Shape {
    public double Radius { get; set; }
    // Forgot to override CalculateArea!
}
```

### The Solution (Abstract)

By using the `abstract` keyword, we force the compiler to check that every child class has its own math.

C#

```C#
// Use 'abstract' so this class cannot be instanced
public abstract class Shape
{
    public string Name { get; set; }
    public abstract string Color { get; set; } // Property can be abstract too

    public Shape(string name, string color) {
        Name = name;
        Color = color;
    }

    // Abstract methods: No body {}, just a semicolon.
    // This FORCES child classes to write their own version.
    public abstract double CalculateArea();
    public abstract double CalculatePerimeter();

    // Concrete method: Child classes inherit this exactly as is.
    public string GetBasicInfo() => $"{Name} - Color: {Color}";
}
```

---

## 3. Implementation: Concrete Derived Classes

When you inherit from an abstract class, you use the `override` keyword to fulfill the contract.

### Circle & Rectangle Examples

C#

```C#
public class Circle : Shape 
{
    public double Radius { get; set; }

    public Circle(string name, string color, double radius) : base(name, color) {
        Radius = radius;
    }

    public override double CalculateArea() => Math.PI * Radius * Radius;
    public override double CalculatePerimeter() => 2 * Math.PI * Radius;
}

public class Rectangle : Shape 
{
    public double Width { get; set; }
    public double Height { get; set; }

    public Rectangle(string name, string color, double w, double h) : base(name, color) {
        Width = w;
        Height = h;
    }

    public override double CalculateArea() => Width * Height;
    public override double CalculatePerimeter() => 2 * (Width + Height);
}
```

---

## 4. Polymorphism in Action

Even though you cannot do `new Shape()`, you can still use `Shape` as a **Type**. This allows you to group different objects (Circles, Rectangles) into one list and process them together.

### Example: Shape Management System

C#

```C#
List<Shape> shapes = new List<Shape>();

shapes.Add(new Circle("Small Circle", "Blue", 5.0));
shapes.Add(new Rectangle("Big Box", "Red", 10.0, 20.0));

foreach (Shape s in shapes)
{
    // The program knows which version of CalculateArea() to call 
    // based on the actual object type (Circle or Rectangle)
    Console.WriteLine($"{s.GetBasicInfo()} | Area: {s.CalculateArea():F2}");
}
```