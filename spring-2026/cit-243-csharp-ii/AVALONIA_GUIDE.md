# Avalonia UI Guide for Your Employee Payroll App

## What is Avalonia?

Avalonia is a **cross-platform UI framework** for .NET that works on:
- Windows
- Linux (Fedora, Ubuntu, etc.)
- macOS
- Even mobile platforms

It uses XAML (similar to WPF) for designing UIs.

---

## Understanding the Architecture

### 1. **XAML File (MainWindow.axaml)**
This is your **UI layout** - it's like HTML for desktop apps.

```xml
<Window>              <!-- The main window -->
  <Grid>              <!-- Layout container -->
    <Button />        <!-- A button control -->
  </Grid>
</Window>
```

### 2. **Code-Behind (MainWindow.axaml.cs)**
This is your **C# logic** - it handles user interactions.

```csharp
public partial class MainWindow : Window
{
    private void OnButtonClick(object? sender, RoutedEventArgs e)
    {
        // Your code here
    }
}
```

---

## Key Concepts

### **x:Name Attribute**
This gives your XAML element a name so you can access it in C#:

```xml
<TextBox x:Name="txtName" />
```

```csharp
// In C#, you can now use:
string userName = txtName.Text;
```

### **Event Handlers**
Connect UI events to C# methods:

```xml
<Button Click="OnAddEmployee" />
```

```csharp
private void OnAddEmployee(object? sender, RoutedEventArgs e)
{
    // Handle button click
}
```

### **Common Layout Panels**

1. **StackPanel** - Stacks items vertically or horizontally
   ```xml
   <StackPanel Orientation="Vertical" Spacing="10">
       <Button Content="Button 1"/>
       <Button Content="Button 2"/>
   </StackPanel>
   ```

2. **Grid** - Most flexible, uses rows and columns
   ```xml
   <Grid>
       <Grid.ColumnDefinitions>
           <ColumnDefinition Width="200"/>
           <ColumnDefinition Width="*"/>  <!-- * means "fill remaining" -->
       </Grid.ColumnDefinitions>
       
       <TextBlock Grid.Column="0" Text="Left"/>
       <TextBlock Grid.Column="1" Text="Right"/>
   </Grid>
   ```

3. **DockPanel** - Docks items to edges
   ```xml
   <DockPanel>
       <Button DockPanel.Dock="Top" Content="Header"/>
       <Button DockPanel.Dock="Bottom" Content="Footer"/>
       <TextBlock Text="Center content"/>
   </DockPanel>
   ```

---

## Common Controls

| Control | Purpose | Example |
|---------|---------|---------|
| `<TextBox>` | Text input | `<TextBox x:Name="txtName" Watermark="Enter name"/>` |
| `<Button>` | Clickable button | `<Button Content="Click Me" Click="OnClick"/>` |
| `<TextBlock>` | Display text (not editable) | `<TextBlock Text="Hello World"/>` |
| `<ListBox>` | List of items | `<ListBox x:Name="lstItems"/>` |
| `<ComboBox>` | Dropdown list | `<ComboBox x:Name="cmbOptions"/>` |
| `<CheckBox>` | Checkbox | `<CheckBox Content="Agree" IsChecked="True"/>` |

---

## How Your App Works

### **Flow Diagram:**
```
User fills form → Clicks "Add Employee" button
                        ↓
                OnAddEmployee() method runs
                        ↓
                Validates input fields
                        ↓
                Creates HourlyEmployee/SalariedEmployee/CommissionEmployee
                        ↓
                Adds to employees list
                        ↓
                RefreshEmployeeList() updates the ListBox
                        ↓
                User sees employee in list with calculated pay
```

### **Key Parts Explained:**

1. **Dynamic Panel Visibility**
   ```csharp
   private void OnEmployeeTypeChanged(object? sender, SelectionChangedEventArgs e)
   {
       // Hide all panels
       pnlHourly.IsVisible = false;
       pnlSalaried.IsVisible = false;
       pnlCommission.IsVisible = false;
       
       // Show only the relevant one
       switch (cmbEmployeeType.SelectedIndex)
       {
           case 0: pnlHourly.IsVisible = true; break;
           // etc...
       }
   }
   ```

2. **Creating Employees**
   ```csharp
   // Parse user input
   decimal.TryParse(txtHourlyRate.Text, out decimal hourlyRate);
   
   // Create employee object
   var employee = new HourlyEmployee(
       txtName.Text,
       txtId.Text,
       txtDepartment.Text,
       txtHireDate.Text,
       hourlyRate,
       hoursWorked
   );
   
   // Add to list
   employees.Add(employee);
   ```

3. **Displaying in ListBox**
   ```csharp
   lstEmployees.ItemsSource = employees.Select(e => e.GetInfo()).ToList();
   ```

---

## Important Avalonia Specifics

### **1. Null Safety**
Avalonia uses nullable reference types:
```csharp
private void OnClick(object? sender, RoutedEventArgs e)
//                          ↑ Note the ? - sender can be null
```

### **2. Async/Await for Dialogs**
```csharp
await messageWindow.ShowDialog(this);
```

### **3. Thickness for Margins**
```csharp
new Avalonia.Thickness(20)        // All sides = 20
new Avalonia.Thickness(10, 20)    // Left/Right=10, Top/Bottom=20
```

---

## Common Issues & Solutions

### **Issue 1: "InitializeComponent() not found"**
**Solution:** Make sure your XAML file has `x:Class` attribute:
```xml
<Window x:Class="EmployeePayrollApp.MainWindow">
```

### **Issue 2: "Element not found in code"**
**Solution:** Add `x:Name` attribute in XAML:
```xml
<TextBox x:Name="txtName" />
```

### **Issue 3: "Event handler doesn't fire"**
**Solution:** Make sure method signature matches:
```csharp
private void OnClick(object? sender, RoutedEventArgs e)
//           ↑ Must be void
//                  ↑ Must have these parameters
```

### **Issue 4: "Can't see changes in UI"**
**Solution:** Call `RefreshEmployeeList()` or update `ItemsSource`:
```csharp
lstEmployees.ItemsSource = null;  // Clear
lstEmployees.ItemsSource = newList;  // Set new data
```

---

## Testing Your App

### **1. Build and Run**
```bash
dotnet build
dotnet run
```

### **2. Test Scenarios**

**Test Hourly Employee:**
- Name: John Doe
- ID: H001
- Department: Engineering
- Hire Date: 01/15/2024
- Hourly Rate: 25
- Hours Worked: 45
- Expected: Shows overtime pay (40 regular + 5 overtime at 1.5x)

**Test Salaried Employee:**
- Name: Jane Smith
- ID: S001
- Department: Management
- Hire Date: 01/01/2023
- Annual Salary: 52000
- Expected: Weekly pay = 52000 / 52 = $1,000

**Test Commission Employee:**
- Name: Bob Sales
- ID: C001
- Department: Sales
- Hire Date: 03/01/2024
- Base Pay: 500
- Sales Amount: 10000
- Commission Rate: 0.05
- Expected: 500 + (10000 * 0.05) = $1,000

---

## File Structure

```
YourProject/
├── MainWindow.axaml           ← UI layout (XAML)
├── MainWindow.axaml.cs        ← UI logic (C#)
├── mod-employee.cs            ← Employee classes
├── Program.cs                 ← App entry point
├── App.axaml                  ← App-level resources
└── App.axaml.cs               ← App initialization
```

---

## Next Steps & Improvements

1. **Add DatePicker** for hire date instead of TextBox
   ```xml
   <DatePicker x:Name="dpHireDate"/>
   ```

2. **Add NumericUpDown** for numbers
   ```xml
   <NumericUpDown x:Name="numHourlyRate" Minimum="0" FormatString="F2"/>
   ```

3. **Add Data Validation** with colors
   ```csharp
   if (string.IsNullOrWhiteSpace(txtName.Text))
   {
       txtName.BorderBrush = Brushes.Red;
       return;
   }
   ```

4. **Save to File** (JSON or database)
   ```csharp
   System.IO.File.WriteAllText("employees.json", 
       JsonSerializer.Serialize(employees));
   ```

5. **Add Search/Filter** functionality
   ```csharp
   var filtered = employees.Where(e => 
       e.EmployeeName.Contains(searchText)).ToList();
   ```

---

## Resources

- **Official Docs:** https://docs.avaloniaui.net/
- **Samples:** https://github.com/AvaloniaUI/Avalonia.Samples
- **Community:** https://github.com/AvaloniaUI/Avalonia/discussions

---

## Linux-Specific Notes (Fedora 43)

Your app should work fine on Fedora! Avalonia uses:
- **Skia** for rendering (cross-platform graphics)
- **X11/Wayland** support built-in

Make sure you have:
```bash
dotnet --version  # Should be .NET 6+ or .NET 8+
```

If you get font issues:
```bash
sudo dnf install fontconfig
```

---

Good luck with your school project! 🚀
