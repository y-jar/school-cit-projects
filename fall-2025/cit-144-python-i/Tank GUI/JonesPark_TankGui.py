# Program name: JonesPark_TankGui.py
# Date / version / revision: 12/6/25 12? 1
# Programmer(s): ParkとClaude(sonnet4.5)
    # Testing at one point used Gemini


# What the program does(same as old one just with a GUI): 
#   This program takes the input 
#   for height and radius of the user's chosen sample of 
#   a cylender and then displays the volume in cubic feet 
#   and gallons, and displays the weight if it were water 
#   in pounds. and lastly it will also display the top 
#   surface area and cylidrycal surface area and add them 
#   together and show that result.
# Variable names, types, and definitions(Printed):
#   - height: float - height of tank in feet
#   - radius: float - radius of tank in feet
#   - Tank object: stores dimensions and calculates properties
#   - root: tkinter main window object
#   - height_entry: tkinter Entry widget for height input
#   - radius_entry: tkinter Entry widget for radius input
#   - results_text: tkinter Text widget for displaying calculation results
# Expected inputs: Height and radius (positive numbers) via GUI entry fields
# Outputs: Volume, weight, and surface area calculations displayed in GUI
# Limitations: Requires positive numeric values for height and radius
# Dependencies: tkinter (python3-tk package), math
# Included Classes and Functions: Tank class, TankCalculatorGUI class
# Results of testing: [To be documented]
# Other: GUI implementation using tkinter

# ====================================================\
# GOAL(my assingment*):
# Use AI to incorporate your Tank Class into a GUI, using tkInter.  
#   The GUI must provide the necessary inputs and outputs.  In successive 
#   prompts, change colors and GUI window size to something pleasing. Add 
#   internal documentation.
# 
# Upload the .py file showing all your prompts and the AI outputs for each 
#   iteration and your testing documentation below.  Include screen snippets 
#   showing the app actually running.
# ====================================================


# ====================================================
# IMPORT SECTION
# ====================================================
# Import tkinter for GUI components
import tkinter as tk
# Import messagebox for displaying error/info dialogs
from tkinter import messagebox
# Import math for mathematical calculations (pi, etc.)
import math

# ====================================================
# TANK CLASS - Handles all tank calculations
# ====================================================

class Tank:
    """
    Tank class for calculating cylindrical tank properties.
    Stores tank dimensions and provides methods for volume, weight, and surface area.
    
    This class encapsulates all calculations related to a cylindrical tank,
    including volume conversions, weight calculations, and surface area computations.
    """
    
    # ==================== CLASS CONSTANTS ====================
    # These constants are shared by all Tank instances
    # They define conversion factors used throughout the calculations
    
    CUBIC_FEET_TO_GALLONS = 7.48052  # Conversion factor: cubic feet to gallons
                                      # 1 cubic foot = 7.48052 gallons (US liquid)
    
    POUNDS_PER_GALLON = 8.34  # Weight of water: pounds per gallon
                               # 1 gallon of water weighs approximately 8.34 pounds

    def __init__(self, height, radius):
        """
        Constructor: Initializes tank with given dimensions.
        
        This method is called when creating a new Tank object. It stores
        the height and radius as private attributes (using name mangling
        with double underscore prefix) to encapsulate the data.
        
        Args:
            height (float): Height of the cylindrical tank in feet
            radius (float): Radius of the cylindrical tank in feet
        
        Example:
            my_tank = Tank(10.0, 5.0)  # Creates a tank 10 feet tall, 5 feet radius
        """
        # Store height as private attribute
        # The double underscore makes this a "private" variable in Python
        self.__valHeight = height
        
        # Store radius as private attribute
        # This prevents direct access from outside the class
        self.__valRadius = radius

    def getVoluFeet(self):
        """
        Calculates volume of the tank in cubic feet.
        
        Uses the formula for volume of a cylinder: V = π * r² * h
        Where:
            π (pi) ≈ 3.14159...
            r = radius of the cylinder
            h = height of the cylinder
        
        Returns:
            float: Volume in cubic feet
        
        Example:
            If radius = 5 feet and height = 10 feet:
            V = π * 5² * 10 = π * 25 * 10 = 785.4 cubic feet
        """
        # Calculate: pi * radius squared * height
        # The ** operator is used for exponentiation (raising to a power)
        return math.pi * (self.__valRadius ** 2) * self.__valHeight
    
    def getVoluGallons(self):
        """
        Calculates volume of the tank in gallons.
        
        First calculates the volume in cubic feet, then converts to gallons
        using the conversion constant (1 cubic foot = 7.48052 gallons).
        
        Returns:
            float: Volume in gallons (US liquid gallons)
        
        Process:
            1. Get volume in cubic feet
            2. Multiply by conversion factor to get gallons
        """
        # First, get the volume in cubic feet by calling our other method
        cubicFeet = self.getVoluFeet()
        
        # Convert cubic feet to gallons using our class constant
        # This is a simple multiplication: cubic_feet * gallons_per_cubic_foot
        return cubicFeet * self.CUBIC_FEET_TO_GALLONS
    
    def getWaterInPounds(self):
        """
        Calculates weight of water if tank is completely filled.
        
        Assumes the tank is filled with water at standard temperature.
        Calculates total weight by converting volume to gallons, then
        multiplying by the weight of water per gallon.
        
        Returns:
            float: Weight in pounds
        
        Process:
            1. Get volume in gallons
            2. Multiply by pounds per gallon (8.34 lbs/gal)
        
        Note:
            This assumes pure water at approximately 62°F (17°C).
            Actual weight may vary slightly with temperature and impurities.
        """
        # Get the total volume in gallons
        gallons = self.getVoluGallons()
        
        # Calculate total weight: gallons * pounds_per_gallon
        # Water weighs approximately 8.34 pounds per gallon
        return gallons * self.POUNDS_PER_GALLON
    
    def getSurfaceOfTop(self):
        """
        Calculates surface area of the top circular face of the tank.
        
        Uses the formula for area of a circle: A = π * r²
        Where:
            π (pi) ≈ 3.14159...
            r = radius of the circle
        
        Returns:
            float: Top surface area in square feet
        
        Example:
            If radius = 5 feet:
            A = π * 5² = π * 25 = 78.54 square feet
        
        Note:
            This represents only the TOP circle. For a closed tank,
            you'd need to double this to include the bottom as well.
        """
        # Calculate area of circle: pi * radius squared
        return math.pi * (self.__valRadius ** 2)
    
    def getSurfaceOfsides(self):
        """
        Calculates cylindrical (lateral) surface area - the "sides" of the tank.
        
        Uses the formula for lateral surface area of a cylinder: A = 2 * π * r * h
        Where:
            π (pi) ≈ 3.14159...
            r = radius of the cylinder
            h = height of the cylinder
        
        Returns:
            float: Cylindrical surface area in square feet
        
        Explanation:
            Imagine "unrolling" the cylinder into a rectangle.
            The width of this rectangle is the circumference: 2πr
            The height is the cylinder's height: h
            Area = width * height = 2πr * h
        
        Example:
            If radius = 5 feet and height = 10 feet:
            A = 2 * π * 5 * 10 = 314.16 square feet
        """
        # Calculate lateral surface area: 2 * pi * radius * height
        # This is the "wrap-around" surface, not including top or bottom
        return 2 * math.pi * self.__valRadius * self.__valHeight
    
    def getTotalSurfaceArea(self):
        """
        Calculates total surface area (top + cylindrical sides).
        
        Combines the top circular area with the cylindrical side area
        to get the total exposed surface area of the tank (excluding bottom).
        
        Returns:
            float: Total surface area in square feet
        
        Calculation:
            Total = Top area + Side area
            Total = (π * r²) + (2 * π * r * h)
        
        Note:
            This assumes the tank has no bottom, or you're only interested
            in the top and sides. For a fully enclosed tank, you would need
            to add another circle area for the bottom.
        """
        # Add together the top surface area and the cylindrical side area
        # Uses our existing methods to avoid code duplication
        return self.getSurfaceOfTop() + self.getSurfaceOfsides()


# ====================================================
# GUI CLASS - Manages the graphical user interface
# ====================================================

class TankCalculatorGUI:
    """
    GUI class for Tank Calculator application.
    
    This class creates and manages the graphical user interface using tkinter.
    It handles:
        - Window creation and configuration
        - Widget placement (labels, entries, buttons, text areas)
        - User input collection and validation
        - Calculation triggering
        - Results display
    
    The GUI provides a user-friendly alternative to the command-line interface,
    allowing users to input tank dimensions and view results in a visual format.
    """
    
    def __init__(self, root):
        """
        Constructor: Sets up the GUI window and all widgets.
        
        This is called once when the GUI is first created. It initializes
        the main window properties and calls setup_ui() to create all
        the visual components.
        
        Args:
            root: tkinter root window object (the main application window)
        
        Instance Variables Created:
            self.root: Reference to the main window
            self.height_entry: Entry widget for height input
            self.radius_entry: Entry widget for radius input
            self.results_text: Text widget for displaying results
        """
        # Store reference to the main window so we can access it throughout the class
        self.root = root
        
        # Set the window title that appears in the title bar
        self.root.title("Tank Calculator")
        
        # Set the window size: 750 pixels wide by 700 pixels tall
        # Increased width from 650 to 750 to ensure no text cutoff in results
        # Height remains at 700 for comfortable vertical display
        self.root.geometry("750x700")
        
        # Set the background color of the main window to dark purple
        # Using hex color code #3d2b4f for an elegant dark purple
        self.root.configure(bg="#3d2b4f")
        
        # Prevent the user from resizing the window
        # This keeps our layout consistent and prevents widgets from looking strange
        self.root.resizable(False, False)
        
        # Call our method to create and arrange all the GUI components
        self.setup_ui()
    
    def setup_ui(self):
        """
        Creates and arranges all GUI elements (labels, entries, buttons, text area).
        
        This method is responsible for building the entire visual interface.
        It's organized into sections for easier maintenance:
            1. Title section - displays the app name
            2. Input section - contains entry fields for height and radius
            3. Button section - contains the Calculate button
            4. Results section - displays calculation output
        
        Layout Strategy:
            - Uses frames to group related widgets
            - Uses pack() for vertical stacking of major sections
            - Uses grid() for aligned input fields
            - Colors and fonts are chosen for readability and aesthetics
        """
        
        # ==================== TITLE SECTION ====================
        # Create a colored banner at the top of the window
        
        # Create a frame (container) for the title
        # bg="#2c3e50" sets a dark blue-gray background color
        # height=70 makes the banner 70 pixels tall (increased from 60)
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=70)
        
        # pack() adds the frame to the window
        # fill=tk.X makes it stretch horizontally to fill the window width
        # pady=(0, 20) adds 0 pixels padding on top, 20 pixels on bottom
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        # pack_propagate(False) prevents the frame from shrinking to fit its contents
        # This maintains our fixed height of 70 pixels
        title_frame.pack_propagate(False)
        
        # Create the title label with styling
        title_label = tk.Label(
            title_frame,                    # Place it in the title_frame
            text="TANK CALCULATOR :)",       # The text to display
            font=("Arial", 20, "bold"),     # Font: Arial, 20pt, bold (increased from 18)
            bg="#2c3e50",                   # Background matches the frame
            fg="white"                      # Foreground (text) color is white
        )
        # pack with expand=True centers the label within the frame
        title_label.pack(expand=True)
        
        # ==================== INPUT SECTION ====================
        # Create the area where users enter height and radius values
        
        # Create a frame to hold the input fields
        # padx=20 adds 20 pixels of padding on left and right sides
        # bg="#3d2b4f" sets the background to match the main window (dark purple)
        input_frame = tk.Frame(self.root, padx=20, bg="#3d2b4f")
        # pady=10 adds 10 pixels of spacing above and below this frame
        input_frame.pack(pady=10)
        
        # --- Height Input ---
        
        # Create a label that says "Height (feet):"
        height_label = tk.Label(
            input_frame,                # Place it in the input_frame
            text="Height (feet):",      # Label text
            font=("Arial", 13),         # Font: Arial, 13pt (increased from 12)
            bg="#3d2b4f",               # Background matches frame (dark purple)
            fg="white"                  # White text for contrast on dark background
        )
        # grid() places widgets in a table-like structure
        # row=0 means first row, column=0 means first column
        # sticky="w" aligns the label to the left (west)
        # pady=5 adds 5 pixels spacing above and below
        height_label.grid(row=0, column=0, sticky="w", pady=5)
        
        # Create an entry field where users type the height value
        self.height_entry = tk.Entry(
            input_frame,                # Place it in the input_frame
            font=("Arial", 13),         # Font: Arial, 13pt (increased from 12)
            width=25                    # Width: 25 characters wide (increased from 20)
        )
        # Place in row 0 (same row as height_label), column 1 (to the right)
        # padx=10 adds 10 pixels spacing on left and right
        self.height_entry.grid(row=0, column=1, padx=10, pady=5)
        
        # --- Radius Input ---
        
        # Create a label that says "Radius (feet):"
        radius_label = tk.Label(
            input_frame,                # Place it in the input_frame
            text="Radius (feet):",      # Label text
            font=("Arial", 13),         # Font: Arial, 13pt (increased from 12)
            bg="#3d2b4f",               # Background matches frame (dark purple)
            fg="white"                  # White text for contrast on dark background
        )
        # row=1 means second row (below the height input)
        radius_label.grid(row=1, column=0, sticky="w", pady=5)
        
        # Create an entry field where users type the radius value
        self.radius_entry = tk.Entry(
            input_frame,                # Place it in the input_frame
            font=("Arial", 13),         # Font: Arial, 13pt (increased from 12)
            width=25                    # Width: 25 characters wide (increased from 20)
        )
        # Place in row 1, column 1 (aligned with height_entry above it)
        self.radius_entry.grid(row=1, column=1, padx=10, pady=5)
        
        # ==================== CALCULATE BUTTON ====================
        # Create the button that triggers the calculation
        
        calculate_btn = tk.Button(
            self.root,                      # Place it directly in the main window
            text="Calculate",               # Button text
            font=("Arial", 13, "bold"),     # Font: Arial, 13pt, bold (increased from 12)
            bg="#3498db",                   # Background color: bright blue
            fg="white",                     # Foreground (text) color: white
            padx=30,                        # Internal padding: 30 pixels left/right (increased from 20)
            pady=12,                        # Internal padding: 12 pixels top/bottom (increased from 10)
            command=self.calculate          # Function to call when clicked
        )
        # pady=15 adds spacing above and below the button
        calculate_btn.pack(pady=15)
        
        # ==================== RESULTS SECTION ====================
        # Create the area where calculation results are displayed
        
        # Create a frame to hold the results components
        # bg="#3d2b4f" sets the background to match the main window (dark purple)
        results_frame = tk.Frame(self.root, padx=20, bg="#3d2b4f")
        # fill=tk.BOTH makes it expand to fill available space horizontally and vertically
        # expand=True allows it to take up remaining space in the window
        # pady=(0, 20) adds 20 pixels padding at the bottom
        results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Create a label that says "Results:"
        results_label = tk.Label(
            results_frame,              # Place it in results_frame
            text="Results:",            # Label text
            font=("Arial", 13, "bold"), # Font: Arial, 13pt, bold (increased from 12)
            bg="#3d2b4f",               # Background matches frame (dark purple)
            fg="white"                  # White text for contrast on dark background
        )
        # anchor="w" aligns the label to the left
        results_label.pack(anchor="w")
        
        # Create a text widget for displaying the calculation results
        # Text widgets allow multiple lines and can be scrolled
        self.results_text = tk.Text(
            results_frame,              # Place it in results_frame
            font=("Courier", 11),       # Font: Courier (monospaced), 11pt
                                        # Monospaced font keeps columns aligned
            height=20,                  # Height: 20 lines of text
                                        # More vertical space prevents text wrapping
            width=80,                   # Width: 80 characters (increased from 70)
                                        # Extra width ensures full text visibility
            state=tk.DISABLED,          # Start in disabled (read-only) state
                                        # This prevents users from editing the results
            bg="#ecf0f1",               # Background: light gray color
            wrap=tk.NONE                # Disable text wrapping for cleaner display
        )
        # pady=5 adds spacing above and below the text widget
        self.results_text.pack(pady=5)
    
    def calculate(self):
        """
        Event handler for Calculate button.
        
        This method is called automatically when the user clicks the Calculate button.
        It performs the following steps:
            1. Retrieves values from the entry fields
            2. Validates the input (checks for valid numbers and positive values)
            3. Creates a Tank object with the validated dimensions
            4. Calculates all tank properties using Tank class methods
            5. Formats the results into a readable string
            6. Displays the results in the text widget
        
        Error Handling:
            - Shows error dialog if input is not numeric
            - Shows error dialog if values are not positive
            - Uses try-except to catch ValueError exceptions
        
        Returns:
            None (updates GUI directly)
        """
        
        try:
            # ==================== STEP 1: GET INPUT VALUES ====================
            # Retrieve the text from both entry fields and convert to float
            # .get() retrieves the string from the entry widget
            # float() converts the string to a floating-point number
            # This can raise ValueError if the string is not a valid number
            height = float(self.height_entry.get())
            radius = float(self.radius_entry.get())
            
            # ==================== STEP 2: VALIDATE INPUT ====================
            # Check if the values are positive (greater than zero)
            # Negative or zero dimensions don't make sense for a physical tank
            if height <= 0 or radius <= 0:
                # Show an error dialog box to the user
                # messagebox.showerror creates a popup with an error icon
                messagebox.showerror(
                    "Invalid Input",                                    # Dialog title
                    "Height and radius must be positive numbers!"       # Error message
                )
                # Return early - don't proceed with calculations
                return
            
            # ==================== STEP 3: CREATE TANK OBJECT ====================
            # If we reach this point, input is valid
            # Create a new Tank object with the validated height and radius
            tank = Tank(height, radius)
            
            # ==================== STEP 4: CALCULATE ALL VALUES ====================
            # Call all the Tank class methods to compute the various properties
            # These will be used in our formatted results string
            
            volume_feet = tank.getVoluFeet()        # Volume in cubic feet
            volume_gallons = tank.getVoluGallons()  # Volume in gallons
            water_weight = tank.getWaterInPounds()  # Weight of water in pounds
            top_surface = tank.getSurfaceOfTop()    # Top surface area in sq ft
            side_surface = tank.getSurfaceOfsides() # Cylindrical surface in sq ft
            total_surface = tank.getTotalSurfaceArea()  # Total surface area in sq ft
            
            # ==================== STEP 5: FORMAT RESULTS STRING ====================
            # Build a formatted string with labels and values on separate lines
            # This prevents text wrapping and makes results much easier to read
            # Each measurement has a descriptive line followed by the value on the next line
            
            # Start with a separator line (50 equal signs)
            results = "=" * 50 + "\n"
            
            # Add centered header
            results += "                 The Results:\n"
            
            # Add another separator line
            results += "=" * 50 + "\n\n"
            
            # ==================== VOLUME MEASUREMENTS ====================
            # Display volume in cubic feet - label on one line, value on next
            results += "The Volume (Cubic Feet):\n"
            results += f"    {volume_feet:.2f} ft³\n\n"
            
            # Display volume in gallons - label on one line, value on next
            results += "The Volume (Gallons):\n"
            results += f"    {volume_gallons:.2f} gal\n\n"
            
            # ==================== WEIGHT MEASUREMENT ====================
            # Display water weight - label on one line, value on next
            results += "The Weight of Volume (Pounds):\n"
            results += f"    {water_weight:.2f} lbs\n\n"
            
            # ==================== SURFACE AREA MEASUREMENTS ====================
            # Display top surface area - label on one line, value on next
            results += "The Top Surface (Square Feet):\n"
            results += f"    {top_surface:.2f} ft²\n\n"
            
            # Display cylindrical surface area - label on one line, value on next
            results += "The Cylindrical Surface (Square Feet):\n"
            results += f"    {side_surface:.2f} ft²\n\n"
            
            # Display total surface area - label on one line, value on next
            results += "The Total Surface Area (Square Feet):\n"
            results += f"    {total_surface:.2f} ft²\n\n"
            
            # Add final separator line
            results += "=" * 50
            
            # ==================== STEP 6: DISPLAY RESULTS ====================
            # Update the text widget to show the results
            
            # Enable the text widget temporarily so we can modify it
            # Remember, we set it to DISABLED state to prevent user editing
            self.results_text.config(state=tk.NORMAL)
            
            # Clear any previous content from the text widget
            # 1.0 means "line 1, character 0" (the very beginning)
            # tk.END means the end of all text
            self.results_text.delete(1.0, tk.END)
            
            # Insert our formatted results string at the beginning
            self.results_text.insert(1.0, results)
            
            # Disable the text widget again to make it read-only
            # This prevents users from accidentally editing the results
            self.results_text.config(state=tk.DISABLED)
            
        except ValueError:
            # ==================== ERROR HANDLING ====================
            # This except block catches ValueError exceptions
            # ValueError is raised when float() can't convert the input to a number
            # For example: if user enters "abc" or leaves a field empty
            
            # Show an error dialog to inform the user
            messagebox.showerror(
                "Invalid Input",                                        # Dialog title
                "Please enter valid numeric values for height and radius!"  # Error message
            )
            # Note: No return needed here since we're at the end of the method


# ====================================================
# MAIN EXECUTION
# ====================================================

# This section only runs when the script is executed directly
# (not when imported as a module by another script)
if __name__ == "__main__":
    
    # ==================== CREATE THE MAIN WINDOW ====================
    # tk.Tk() creates the root window - the main application window
    # This is the foundation of our GUI application
    # Everything else (frames, labels, buttons, etc.) will be placed inside this window
    root = tk.Tk()
    
    # ==================== CREATE THE GUI APPLICATION ====================
    # Instantiate our TankCalculatorGUI class
    # This calls __init__() which sets up all the widgets and layout
    # The 'app' variable holds a reference to our GUI object
    app = TankCalculatorGUI(root)
    
    # ==================== START THE EVENT LOOP ====================
    # mainloop() starts the tkinter event loop
    # This loop continuously:
    #   1. Waits for user events (mouse clicks, key presses, etc.)
    #   2. Processes those events (calls appropriate functions)
    #   3. Updates the display
    #   4. Repeats until the window is closed
    # 
    # The program will "hang" here until the user closes the window
    # Once the window is closed, mainloop() exits and the program ends
    root.mainloop()
    
# ====================================================
# END OF PROGRAM
# ====================================================