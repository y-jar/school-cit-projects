"""
UML CLASS DIAGRAM GENERATOR
===========================

A simple terminal-based tool for brainstorming classes and generating UML diagrams.
Perfect for planning your Python projects before you start coding!

WHAT IT DOES:
- Lets you create classes with attributes and methods
- Shows them as UML diagrams in the terminal
- Generates Python code from your designs
- Saves everything to files (no web services needed!)

HOW TO USE:
1. Run: python uml_generator.py
2. Follow the menu to add classes
3. View your UML diagram
4. Export to Python code when ready!
"""

import os
import pickle
from datetime import datetime


class UMLClass:
    """
    Represents a single class in your UML diagram.
    
    WHY: We need a way to store class information (name, attributes, methods)
    WHAT: This is like a container that holds all the info about one class
    """
    
    def __init__(self, name):
        """Initialize a new class with a name."""
        self.name = name
        self.attributes = []  # List of attributes like ["name: string", "hp: int"]
        self.methods = []     # List of methods like ["attack()", "heal()"]
    
    def add_attribute(self, attribute):
        """Add an attribute to this class."""
        self.attributes.append(attribute)
    
    def add_method(self, method):
        """Add a method to this class."""
        self.methods.append(method)
    
    def to_uml_string(self):
        """
        Convert this class to a UML diagram string.
        
        WHY: We want to display the class in UML format in the terminal
        WHAT: Creates a nice box with the class name, attributes, and methods
        """
        # Calculate the width needed for the box
        max_width = len(self.name)
        for attr in self.attributes:
            max_width = max(max_width, len(attr) + 2)
        for method in self.methods:
            max_width = max(max_width, len(method) + 2)
        
        # Add some padding
        max_width = max(max_width + 4, 30)
        
        # Build the UML box
        lines = []
        lines.append("┌" + "─" * max_width + "┐")
        lines.append("│" + self.name.center(max_width) + "│")
        lines.append("├" + "─" * max_width + "┤")
        
        # Add attributes section
        if self.attributes:
            for attr in self.attributes:
                lines.append("│ - " + attr.ljust(max_width - 3) + "│")
        else:
            lines.append("│ " + "(no attributes)".ljust(max_width - 1) + "│")
        
        lines.append("├" + "─" * max_width + "┤")
        
        # Add methods section
        if self.methods:
            for method in self.methods:
                lines.append("│ + " + method.ljust(max_width - 3) + "│")
        else:
            lines.append("│ " + "(no methods)".ljust(max_width - 1) + "│")
        
        lines.append("└" + "─" * max_width + "┘")
        
        return "\n".join(lines)
    
    def to_python_code(self):
        """
        Generate Python code for this class.
        
        WHY: We want to turn our design into actual runnable code
        WHAT: Creates a Python class definition with __init__ and methods
        """
        code = []
        code.append(f"class {self.name}:")
        code.append(f'    """{self.name} class"""')
        code.append("")
        code.append("    def __init__(self):")
        
        if self.attributes:
            for attr in self.attributes:
                # Extract attribute name (before the colon)
                attr_name = attr.split(":")[0].strip()
                code.append(f"        self.{attr_name} = None  # TODO: Set initial value")
        else:
            code.append("        pass")
        
        code.append("")
        
        for method in self.methods:
            # Extract method name (remove parentheses)
            method_name = method.replace("(", "").replace(")", "").strip()
            code.append(f"    def {method_name}(self):")
            code.append(f'        """TODO: Implement {method_name}"""')
            code.append("        pass")
            code.append("")
        
        return "\n".join(code)


class UMLDiagram:
    """
    Manages a collection of classes for your project.
    
    WHY: We need to keep track of multiple classes and provide operations on them
    WHAT: This is like a project manager that holds all your classes
    """
    
    def __init__(self):
        """Initialize an empty diagram."""
        self.classes = []  # List of UMLClass objects
    
    def add_class(self, uml_class):
        """Add a class to the diagram."""
        self.classes.append(uml_class)
    
    def remove_class(self, class_name):
        """Remove a class from the diagram by name."""
        self.classes = [c for c in self.classes if c.name != class_name]
    
    def get_class(self, class_name):
        """Find and return a class by name."""
        for cls in self.classes:
            if cls.name == class_name:
                return cls
        return None
    
    def display(self):
        """
        Display all classes as UML diagrams.
        
        WHY: Users need to see their current design
        WHAT: Prints all classes in UML format to the terminal
        """
        if not self.classes:
            print("\n📋 No classes in diagram yet!")
            return
        
        print("\n" + "=" * 60)
        print("UML CLASS DIAGRAM".center(60))
        print("=" * 60 + "\n")
        
        for cls in self.classes:
            print(cls.to_uml_string())
            print()  # Blank line between classes
    
    def generate_python_file(self, filename="generated_classes.py"):
        """
        Generate a Python file with all classes.
        
        WHY: Users want to turn their design into actual code they can use
        WHAT: Creates a .py file with all the class definitions
        """
        if not self.classes:
            print("❌ No classes to generate!")
            return
        
        with open(filename, 'w') as f:
            f.write('"""\n')
            f.write("Generated Python Classes from UML Diagram\n")
            f.write(f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write('"""\n\n')
            
            for cls in self.classes:
                f.write(cls.to_python_code())
                f.write("\n\n")
        
        print(f"✅ Python code generated: {filename}")
    
    def save_diagram(self, filename="diagram.pkl"):
        """
        Save the diagram to a file using pickle.
        
        WHY: Users want to save their work and come back to it later
        WHAT: Saves the entire diagram object to a file
        """
        with open(filename, 'wb') as f:
            pickle.dump(self, f)
        print(f"💾 Diagram saved: {filename}")
    
    @staticmethod
    def load_diagram(filename="diagram.pkl"):
        """
        Load a diagram from a file.
        
        WHY: Users want to continue working on a saved diagram
        WHAT: Loads a previously saved diagram from a file
        """
        try:
            with open(filename, 'rb') as f:
                diagram = pickle.load(f)
            print(f"📂 Diagram loaded: {filename}")
            return diagram
        except FileNotFoundError:
            print(f"❌ File not found: {filename}")
            return None


def clear_screen():
    """
    Clear the terminal screen.
    
    WHY: Keeps the interface clean and easy to read
    WHAT: Uses OS-specific commands to clear the screen
    """
    os.system('cls' if os.name == 'nt' else 'clear')


def print_header():
    """Print the application header."""
    print("\n" + "=" * 60)
    print("🎨 UML CLASS DIAGRAM GENERATOR".center(60))
    print("=" * 60)


def add_class_interactive(diagram):
    """
    Interactive function to add a new class.
    
    WHY: We need a user-friendly way to collect class information
    WHAT: Asks questions and creates a UMLClass object
    """
    print("\n➕ ADD NEW CLASS")
    print("-" * 60)
    
    # Get class name
    class_name = input("\nEnter class name (e.g., Player, Enemy, Weapon): ").strip()
    if not class_name:
        print("❌ Class name cannot be empty!")
        return
    
    # Check if class already exists
    if diagram.get_class(class_name):
        print(f"❌ Class '{class_name}' already exists!")
        return
    
    # Create the class
    new_class = UMLClass(class_name)
    
    # Add attributes
    print("\n📝 Add attributes (one per line, format: name: type)")
    print("   Examples: name: string, hp: int, speed: float")
    print("   Press Enter on empty line when done.")
    
    while True:
        attr = input("   Attribute: ").strip()
        if not attr:
            break
        new_class.add_attribute(attr)
    
    # Add methods
    print("\n🔧 Add methods (one per line, include parentheses)")
    print("   Examples: attack(), heal(amount), move()")
    print("   Press Enter on empty line when done.")
    
    while True:
        method = input("   Method: ").strip()
        if not method:
            break
        if '(' not in method:
            method += "()"
        new_class.add_method(method)
    
    # Add to diagram
    diagram.add_class(new_class)
    print(f"\n✅ Class '{class_name}' added successfully!")


def remove_class_interactive(diagram):
    """Interactive function to remove a class."""
    print("\n🗑️  REMOVE CLASS")
    print("-" * 60)
    
    if not diagram.classes:
        print("\n📋 No classes to remove!")
        return
    
    # Show available classes
    print("\nAvailable classes:")
    for i, cls in enumerate(diagram.classes, 1):
        print(f"  {i}. {cls.name}")
    
    # Get user choice
    try:
        choice = int(input("\nEnter number of class to remove (0 to cancel): "))
        if choice == 0:
            return
        if 1 <= choice <= len(diagram.classes):
            removed_class = diagram.classes[choice - 1]
            diagram.remove_class(removed_class.name)
            print(f"✅ Class '{removed_class.name}' removed!")
        else:
            print("❌ Invalid choice!")
    except ValueError:
        print("❌ Please enter a number!")


def main_menu():
    """
    Main menu and program loop.
    
    WHY: Users need a way to navigate the program
    WHAT: Shows options and handles user choices
    """
    diagram = UMLDiagram()
    
    while True:
        clear_screen()
        print_header()
        
        print("\n📚 MAIN MENU")
        print("-" * 60)
        print("1. Add a new class")
        print("2. View UML diagram")
        print("3. Remove a class")
        print("4. Generate Python code")
        print("5. Save diagram to file")
        print("6. Load diagram from file")
        print("7. Exit")
        print("-" * 60)
        
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            add_class_interactive(diagram)
            input("\nPress Enter to continue...")
        
        elif choice == '2':
            clear_screen()
            diagram.display()
            input("\nPress Enter to continue...")
        
        elif choice == '3':
            remove_class_interactive(diagram)
            input("\nPress Enter to continue...")
        
        elif choice == '4':
            print("\n📄 GENERATE PYTHON CODE")
            print("-" * 60)
            filename = input("\nEnter filename (default: generated_classes.py): ").strip()
            if not filename:
                filename = "generated_classes.py"
            if not filename.endswith('.py'):
                filename += '.py'
            diagram.generate_python_file(filename)
            input("\nPress Enter to continue...")
        
        elif choice == '5':
            print("\n💾 SAVE DIAGRAM")
            print("-" * 60)
            filename = input("\nEnter filename (default: diagram.pkl): ").strip()
            if not filename:
                filename = "diagram.pkl"
            diagram.save_diagram(filename)
            input("\nPress Enter to continue...")
        
        elif choice == '6':
            print("\n📂 LOAD DIAGRAM")
            print("-" * 60)
            filename = input("\nEnter filename (default: diagram.pkl): ").strip()
            if not filename:
                filename = "diagram.pkl"
            loaded = UMLDiagram.load_diagram(filename)
            if loaded:
                diagram = loaded
            input("\nPress Enter to continue...")
        
        elif choice == '7':
            print("\n👋 Thanks for using UML Class Diagram Generator!")
            print("    Happy coding! 🚀\n")
            break
        
        else:
            print("\n❌ Invalid choice! Please enter 1-7.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    # Start the program!
    main_menu()