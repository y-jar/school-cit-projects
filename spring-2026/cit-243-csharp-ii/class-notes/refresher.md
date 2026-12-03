# C# II Comprehensive Guide: OOP, Inheritance, Polymorphism & Windows Forms

## Part 1: C# Fundamentals Refresher

### Basic Syntax Review

C# is statically-typed, object-oriented, and runs on the .NET framework. Here's the minimal structure:

```csharp
using System;

class Program
{
    static void Main()
    {
        Console.WriteLine("Hello, C#!");
    }
}
```

**Key points:** Variables need types, statements end with semicolons, and everything lives in classes.

### Data Types

```csharp
int age = 25;                    // Whole numbers
double salary = 50000.50;        // Decimal numbers
string name = "Alice";           // Text
bool isStudent = true;           // True/False
char grade = 'A';                // Single character
```

### Control Flow

```csharp
// If/Else
if (age >= 18)
    Console.WriteLine("Adult");
else
    Console.WriteLine("Minor");

// Loops
for (int i = 0; i < 5; i++)
    Console.WriteLine(i);

while (count > 0)
    count--;

foreach (int num in numbers)
    Console.WriteLine(num);
```

---

## Part 2: Object-Oriented Programming (OOP) Foundations

OOP is about organizing code into **objects** that bundle data (properties) and behavior (methods) together.

### Classes and Objects

A **class** is a blueprint; an **object** is an instance of that class.

```csharp
// Define a class
class Car
{
    // Properties (data)
    public string Make { get; set; }
    public string Model { get; set; }
    public int Year { get; set; }

    // Constructor (initializes the object)
    public Car(string make, string model, int year)
    {
        Make = make;
        Model = model;
        Year = year;
    }

    // Method (behavior)
    public void Drive()
    {
        Console.WriteLine($"{Year} {Make} {Model} is driving!");
    }
}

// Create objects (instances)
Car myCar = new Car("Toyota", "Camry", 2020);
myCar.Drive();  // Output: 2020 Toyota Camry is driving!
```

**Properties** store data. The `{ get; set; }` syntax allows reading and writing values.

**Constructors** are special methods that run when you create an object-perfect for initialization.

### Access Modifiers

```csharp
public string Name { get; set; }        // Anyone can access
private int _age;                        // Only this class can access
protected string Id { get; set; }        // This class + derived classes
internal int Count { get; set; }         // This assembly only
```

Convention: Use `private` by default, `public` only when needed.

---

## Part 3: Inheritance (Deep Dive)

**Inheritance** lets you create a new class based on an existing class, inheriting its properties and methods.

### Why Inheritance?

Imagine you're building a game with different character types. Instead of writing properties and methods for each type separately, you can create a base class with shared functionality.

### Example: Character Hierarchy

```csharp
// Base class (parent)
class Character
{
    public string Name { get; set; }
    public int Health { get; set; }

    public Character(string name, int health)
    {
        Name = name;
        Health = health;
    }

    public virtual void TakeDamage(int damage)
    {
        Health -= damage;
        Console.WriteLine($"{Name} took {damage} damage. Health: {Health}");
    }

    public virtual void Attack()
    {
        Console.WriteLine($"{Name} attacks!");
    }
}

// Derived class (child) - inherits from Character
class Warrior : Character
{
    public int Strength { get; set; }

    public Warrior(string name, int health, int strength) : base(name, health)
    {
        Strength = strength;
    }

    // Override the Attack method (we'll explain this below)
    public override void Attack()
    {
        Console.WriteLine($"{Name} swings a sword with strength {Strength}!");
    }
}

// Another derived class
class Mage : Character
{
    public int Mana { get; set; }

    public Mage(string name, int health, int mana) : base(name, health)
    {
        Mana = mana;
    }

    public override void Attack()
    {
        Console.WriteLine($"{Name} casts a spell using {Mana} mana!");
        Mana -= 10;
    }
}

// Usage
Character warrior = new Warrior("Conan", 100, 15);
Character mage = new Mage("Merlin", 60, 50);

warrior.Attack();  // Output: Conan swings a sword with strength 15!
mage.Attack();     // Output: Merlin casts a spell using 50 mana!
```

**Key inheritance concepts:**

- **`:` (colon)** means "inherits from"
- **`base()`** calls the parent class's constructor
- **`virtual`** marks a method that can be overridden in derived classes
- **`override`** redefines a parent method in the child class

---

## Part 4: Polymorphism (Deep Dive)

**Polymorphism** means "many shapes." It allows you to use a parent class reference to point to child class objects, and call methods that behave differently depending on which child it actually is.

### The Power of Polymorphism

```csharp
// This is polymorphism in action!
Character[] characters = new Character[3]
{
    new Warrior("Conan", 100, 15),
    new Mage("Merlin", 60, 50),
    new Warrior("Aragorn", 90, 14)
};

// Same method call, different behaviors!
foreach (Character character in characters)
{
    character.Attack();  // Each attacks differently
}

/* Output:
Conan swings a sword with strength 15!
Merlin casts a spell using 50 mana!
Aragorn swings a sword with strength 14!
*/
```

Even though they're all stored as `Character` objects, they call their specific `Attack()` method. **This is the magic of polymorphism.**

### How It Works

1. You declare a variable using the parent type: `Character warrior`
2. You assign it a child type object: `= new Warrior(...)`
3. When you call `warrior.Attack()`, it runs the **child's version**, not the parent's

```csharp
// This calls Warrior's Attack(), not Character's Attack()
Character fighter = new Warrior("Conan", 100, 15);
fighter.Attack();  // Calls Warrior.Attack()

// This calls Mage's Attack()
Character wizard = new Mage("Merlin", 60, 50);
wizard.Attack();  // Calls Mage.Attack()
```

### Abstract Classes (Optional but Powerful)

Sometimes you want a parent class that can't be instantiated directly-it's just a template for children.

```csharp
// Abstract class-can't do: new Character()
abstract class Character
{
    public string Name { get; set; }
    public int Health { get; set; }

    public Character(string name, int health)
    {
        Name = name;
        Health = health;
    }

    // Abstract method-child classes MUST override this
    public abstract void Attack();

    // Regular method-child classes inherit this
    public virtual void TakeDamage(int damage)
    {
        Health -= damage;
    }
}

// Now Warrior and Mage must implement Attack()
class Warrior : Character
{
    public int Strength { get; set; }
    // ... constructor ...

    public override void Attack()
    {
        Console.WriteLine($"{Name} swings!");
    }
}
```

---

## Part 5: Interfaces (Bonus OOP Concept)

**Interfaces** define a contract-a set of methods that classes must implement. Unlike classes, they don't provide implementation.

```csharp
interface IAttackable
{
    void Attack();
    void TakeDamage(int damage);
}

interface IHealable
{
    void Heal(int amount);
}

// A class can implement multiple interfaces
class Cleric : Character, IHealable
{
    public override void Attack()
    {
        Console.WriteLine($"{Name} smites with holy power!");
    }

    public void Heal(int amount)
    {
        Health += amount;
        Console.WriteLine($"{Name} heals for {amount} HP!");
    }
}
```

Interfaces are useful when unrelated classes need to behave the same way.

---

## Part 6: Windows Forms

### The Fedora Challenge

You're right to worry! Windows Forms is a Windows-specific framework. On Fedora (Linux), you have options:

1. **Use .NET (Core/8+)** - Microsoft's cross-platform version. WinForms works on .NET 6+, including on Linux.
2. **Use an alternative** - Avalonia, GTK#, or wxWidgets for Linux GUI development.
3. **Virtual Machine** - Run Windows in a VM on Fedora.

**Most likely solution:** If your class requires WinForms specifically, ask your instructor about Linux alternatives, or check if you can use .NET 6+ (which supports WinForms on Linux).

### Basic Windows Forms Example (if available)

If you can get WinForms working, here's the structure:

```csharp
using System;
using System.Windows.Forms;

class MyForm : Form
{
    private Button myButton;
    private Label myLabel;

    public MyForm()
    {
        // Set form properties
        this.Text = "Character Creator";
        this.Width = 400;
        this.Height = 300;

        // Create a button
        myButton = new Button();
        myButton.Text = "Create Warrior";
        myButton.Left = 50;
        myButton.Top = 50;
        myButton.Click += MyButton_Click;
        this.Controls.Add(myButton);

        // Create a label
        myLabel = new Label();
        myLabel.Text = "Click the button!";
        myLabel.Left = 50;
        myLabel.Top = 100;
        this.Controls.Add(myLabel);
    }

    private void MyButton_Click(object sender, EventArgs e)
    {
        Warrior warrior = new Warrior("Conan", 100, 15);
        myLabel.Text = $"Created: {warrior.Name}";
    }

    static void Main()
    {
        Application.Run(new MyForm());
    }
}
```

**Key points:**

- Your form class inherits from `Form`
- Add controls (buttons, labels) in the constructor
- Subscribe to events with `+=` and event handlers
- `Application.Run()` starts the GUI loop

### Linux Alternative: Avalonia Example

If WinForms doesn't work, Avalonia is cross-platform:

```csharp
using Avalonia.Controls;
using Avalonia.Markup.Xaml;

public class MainWindow : Window
{
    public MainWindow()
    {
        InitializeComponent();
    }

    private void InitializeComponent()
    {
        AvaloniaXamlLoader.Load(this);
    }
}
```

---

## Part 7: Putting It All Together

Here's a complete example combining OOP and a simple form:

```csharp
using System;
using System.Windows.Forms;

// Base class
abstract class Character
{
    public string Name { get; set; }
    public int Health { get; set; }

    public Character(string name, int health)
    {
        Name = name;
        Health = health;
    }

    public abstract void Attack();
}

class Warrior : Character
{
    public int Strength { get; set; }

    public Warrior(string name, int health, int strength) : base(name, health)
    {
        Strength = strength;
    }

    public override void Attack()
    {
        Console.WriteLine($"{Name} attacks with strength {Strength}!");
    }

    public override string ToString()
    {
        return $"{Name} (Warrior) - Health: {Health}, Strength: {Strength}";
    }
}

class MyForm : Form
{
    private TextBox nameBox, strengthBox;
    private Button createButton;
    private ListBox characterList;

    public MyForm()
    {
        this.Text = "Character Creator";
        this.Width = 400;
        this.Height = 300;

        // Name input
        Label nameLabel = new Label { Text = "Name:", Left = 10, Top = 10, Width = 50 };
        nameBox = new TextBox { Left = 70, Top = 10, Width = 150 };
        this.Controls.Add(nameLabel);
        this.Controls.Add(nameBox);

        // Strength input
        Label strengthLabel = new Label { Text = "Strength:", Left = 10, Top = 40, Width = 60 };
        strengthBox = new TextBox { Left = 70, Top = 40, Width = 150 };
        this.Controls.Add(strengthLabel);
        this.Controls.Add(strengthBox);

        // Create button
        createButton = new Button { Text = "Create Warrior", Left = 70, Top = 70, Width = 100 };
        createButton.Click += CreateButton_Click;
        this.Controls.Add(createButton);

        // List box
        characterList = new ListBox { Left = 10, Top = 110, Width = 370, Height = 150 };
        this.Controls.Add(characterList);
    }

    private void CreateButton_Click(object sender, EventArgs e)
    {
        if (int.TryParse(strengthBox.Text, out int strength))
        {
            Warrior warrior = new Warrior(nameBox.Text, 100, strength);
            characterList.Items.Add(warrior.ToString());
            nameBox.Clear();
            strengthBox.Clear();
        }
        else
        {
            MessageBox.Show("Enter a valid number for strength!");
        }
    }

    static void Main()
    {
        Application.Run(new MyForm());
    }
}
```

---

## Summary

**Inheritance** = Create child classes that inherit from parent classes **Polymorphism** = Call methods on parent references that behave like children **Abstract classes** = Templates that can't be instantiated **Interfaces** = Contracts for behavior **Windows Forms** = GUI framework (use alternatives on Linux)

Good luck with C# II! Focus on understanding how inheritance creates relationships between classes, and how polymorphism lets you write flexible, reusable code.