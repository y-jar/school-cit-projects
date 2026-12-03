

---

# GUI Enhancements: Validation, ComboBox, & CheckBox

## 1. Using ComboBoxes for Input

**ComboBoxes** provide dropdown menus that prevent user input errors. Instead of letting a user type a shape name (which requires complex validation), a ComboBox limits them to specific, pre-defined choices.

### Setup Instructions (Design View)

1. **Add Control:** Search for **ComboBox** in the Toolbox and drag it onto your form.
    
2. **Name It:** In the Properties view, set the `(Name)` to `cboShapeType`.
    
3. **Add Options:** * Find the `Items` property and click the **...** (ellipsis) button.
    
    - Enter one item per line: `Circle`, `Rectangle`, `Triangle`.
        
4. **Test:** Run the program to ensure the dropdown appears.

## 2. Using CheckBoxes

**CheckBoxes** allow users to toggle specific options on or off.

### Setup Instructions (Design View)

1. **Add Control:** Drag a **CheckBox** from the toolbox.
    
2. **Set Name:** `chkShowArea`.
    
3. **Set Text:** `Show Area In Display`.
    
4. **Default State:** Set `Checked` to `False`.

---

## 3. Implementation Code (C#)

> [!IMPORTANT] **Observation:** In your original code, the validation and creation methods for **Rectangle** and **Triangle** are placeholders. You will need to duplicate the logic used for the Circle to handle those specific fields.

C#

```C#
public class Form1 : Form
{
    // Form controls
    private ComboBox cboShapeType;
    private CheckBox chkShowArea; 
    private List<Shape> shapes; // Collection to store shape objects

    public Form1()
    {
        InitializeComponent();
        shapes = new List<Shape>();

        // Set default selection to the first item (Circle)
        cboShapeType.SelectedIndex = 0;
    }

    /// <summary>
    /// Event handler for the "Add Shape" button.
    /// Validates input, creates the shape, and updates the UI.
    /// </summary>
    private void btnAddShape_Click(object sender, EventArgs e)
    {
        // 1. Validate the inputs
        if (!ValidateInput(out string errorMessage))
        {
            MessageBox.Show(errorMessage, "Invalid Input", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }

        // 2. Create the shape object
        Shape newShape = CreateShape();

        // 3. Add to collection
        shapes.Add(newShape);

        // 4. Update the display list (lstShapes)
        string display = $"{cboShapeType.SelectedItem}: {newShape.GetBasicInfo()}";
        lstShapes.Items.Add(display);

        // 5. Reset fields for next entry
        ClearInputFields();
    }

    private bool ValidateInput(out string errorMessage)
    {
        errorMessage = "";

        // Check if a shape is selected
        if (cboShapeType.SelectedIndex == -1)
        {
            errorMessage = "Please select a shape type.";
            return false;
        }

        // Check color field
        if (string.IsNullOrWhiteSpace(txtColor.Text))
        {
            errorMessage = "Please enter a color.";
            txtColor.Focus();
            return false;
        }

        string shapeType = cboShapeType.SelectedItem.ToString();

        // Specific Validation for Circle
        if (shapeType == "Circle")
        {
            if (string.IsNullOrWhiteSpace(txtRadius.Text))
            {
                errorMessage = "Please enter a radius.";
                txtRadius.Focus();
                return false;
            }
            if (!double.TryParse(txtRadius.Text, out _))
            {
                errorMessage = "Radius must be a valid number.";
                txtRadius.Focus();
                return false;
            }
        }
        
        // TODO: Implement similar validation for Rectangle and Triangle
        
        return true;
    }

    private Shape CreateShape()
    {
        string shapeType = cboShapeType.SelectedItem.ToString();
        string color = txtColor.Text;

        if (shapeType == "Circle")
        {
            double radius = double.Parse(txtRadius.Text);
            return new Circle("Circle", color, radius);
        }
        // TODO: Implement else-if logic for Rectangle and Triangle
        
        return null; 
    }

    private void ClearInputFields()
    {
        txtColor.Clear();
        txtRadius.Clear();
        txtWidth.Clear();
        txtHeight.Clear();
        txtBase.Clear();
        txtSideA.Clear();
        txtSideB.Clear();
        txtSideC.Clear();
        
        txtColor.Focus();
    }
}
```
