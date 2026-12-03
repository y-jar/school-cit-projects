using Avalonia.Controls;
using Avalonia.Interactivity;
using System;
using System.Collections.Generic;
using System.Linq;


namespace EmployeePayrollApp;
public partial class MainWindow : Window
{
    // List to store all employees
    private List<Employee> employees = new List<Employee>();
    public MainWindow()
    {
        InitializeComponent();
        
        // Thius sets the default value for the employee type menu
        cmbEmployeeType.SelectedIndex = 0;
    }
    
    // This handles what the user picks for what type of employee they are going to submmit
    private void OnEmployeeTypeChanged(object? sender, SelectionChangedEventArgs e)
    {
        // Hide all panels f
        panelHourly.IsVisible = false;
        panelSalaried.IsVisible = false;
        panelCommission.IsVisible = false;

        // the the selected pannel based on the index
        switch (cmbEmployeeType.SelectedIndex)
        {
            case 0: // Hourly
                panelHourly.IsVisible = true;
                break;
            case 1: // Salaried
                panelSalaried.IsVisible = true;
                break;
            case 2: // Commission
                panelCommission.IsVisible = true;
                break;
        }
    }
    
    // add employees to the list
    private void BtnAdd_OnClick(object? sender, RoutedEventArgs e)
    {
        // try block for error handling
        try
        {
            // validatw base values: name,id,dpt,hire-date
            //      on wheather or not it has whitespace or is null (as these are important to keep clean)
            if (string.IsNullOrWhiteSpace(txtName.Text) ||
                string.IsNullOrWhiteSpace(txtId.Text) ||
                string.IsNullOrWhiteSpace(txtDepartment.Text) ||
                string.IsNullOrWhiteSpace(txtHireDate.Text))
            {
                //
                ShowMessage("Error", "Please fill all the fields");
                return;
            }

            // if entries are filled, make a new employee and then refresh the list,
            //                                              and then clear the form
            //make a new employee first
            Employee? newEmployee = null;
            
            // create employee based on the type(index)
            switch (cmbEmployeeType.SelectedIndex)
            {
                // HOURLY EMPLOYEE (if rate and hours worked arnt clean)
                case 0:
                    if (!decimal.TryParse(txtHourlyRate.Text, out decimal hourlyRate) ||
                        !decimal.TryParse(txtHoursWorked.Text, out decimal hourlyHoursWorked))
                    {
                        ShowMessage("Error", "Please Enter valid numbers for: \n hours worked and hourly rate");
                        return;
                    }

                    //set the values name, id, dpt, hiredate + rate, hours worked
                    newEmployee = new HourlyEmployee(
                        txtName.Text,
                        txtId.Text,
                        txtDepartment.Text,
                        txtHireDate.Text,
                        hourlyRate,
                        hourlyHoursWorked);
                    break;
                // SALARIED EMPLOYEED (annual salary)
                case 1:
                    if (!decimal.TryParse(txtAnnualSalary.Text, out decimal  annualSalary))
                    {
                        ShowMessage("Error", "Please Enter valid numbers for: \n annual salary");
                        return;
                    }
                    
                    //set the values name, id, dpt, hiredate + rate, hours worked
                    newEmployee = new SalariedEmployee(
                        txtName.Text,
                        txtId.Text,
                        txtDepartment.Text,
                        txtHireDate.Text,
                        annualSalary
                        );
                    break;
                // COMMISSIONED EMPLOYEE (basepay, salesammmount commisioned rate)
                case 2:
                    if (!decimal.TryParse(txtBasePay.Text, out decimal basePay ) ||
                        !decimal.TryParse(txtSalesAmount.Text, out decimal  salesAmount) ||
                        !decimal.TryParse(txtCommissionRate.Text, out decimal  commissionRate))
                    {
                        ShowMessage("Error", "Please Enter valid numbers for: \n Base Pay, Sales, Rate");
                        return;
                    }
                    //set the values name, id, dpt, hiredate + rate, hours worked
                    newEmployee = new CommissionEmployee(
                        txtName.Text,
                        txtId.Text,
                        txtDepartment.Text,
                        txtHireDate.Text,
                        basePay,
                        salesAmount,
                        commissionRate);
                    break;
                // 
                default:
                    ShowMessage("Error", "Please fill all the fields");
                    break;
            }// end of switch
            //add employee and refreash the ouput
            if (newEmployee != null)
            {
                //add to list
                employees.Add(newEmployee);
                // refresh
                RefreshEmployeeList();
                //clear left contents
                ClearForm();
                //can comment out if needed
                ShowMessage("Success", "Employee added");
            }
        }//end of try
        catch (Exception ex)
        {
            //
            ShowMessage("Error", "Error: please pick an employee" + ex.Message);
        }
    }
    
    // clears the form
    private void BtnClear_OnClick(object? sender, RoutedEventArgs e)
    {
        ClearForm();
    }
    
    // clear all  employees
    private void OnClearAll(object? sender, RoutedEventArgs e)
    {
        //if employee count is above 0: clear all, refresh the output, show a pop up
        //                                                  (gonna comment out if it is annoying).
        if (employees.Count > 0)
        {
            employees.Clear(); // cleans the list holding the employees
            RefreshEmployeeList();
            ShowMessage("Success", "Employees cleared");
        }
    }

    // removes a selected employee
    private void OnRemoveEmployee(object? sender, RoutedEventArgs e)
    {
        // if selected index is at or higher than 0 and less than the count:
        // remove the employee, refreshemployeelist, show a pop up (again, might comment out)
        if (lstEmployees.SelectedIndex >= 0 && lstEmployees.SelectedIndex < employees.Count)
        {
            // REMOVE
            employees.RemoveAt(lstEmployees.SelectedIndex);
            // REFRESH
            RefreshEmployeeList();
            // SHOW POPUP
            ShowMessage("Success", "Employee removed");
        }
    }
    
    // not implemented, but for fure cases if i want to experiment on selection based events
    private void OnEmployeeSelected(object? sender, SelectionChangedEventArgs e)
    {
        // 
    }
    
    // `````````````````````````````````````````Methods for Events```````````````````````````````````````````````
    // this contains: clearform   showmessage,    refreshemployeelist
    //            (clears input) (shows a popup) (refresh the display)
    
    // clears all the contents for enterable data
    private void ClearForm()
    {
        txtName.Text = string.Empty;
        txtId.Text = string.Empty;
        txtDepartment.Text = string.Empty;
        txtHireDate.Text = string.Empty;
        txtHourlyRate.Text = string.Empty;
        txtHoursWorked.Text = string.Empty;
        txtAnnualSalary.Text = string.Empty;
        txtBasePay.Text = string.Empty;
        txtSalesAmount.Text = string.Empty;
        txtCommissionRate.Text = string.Empty;
    }

    
    // this handles any calls for errors or pop ups that need a pop up
    // args title and mssg are alls thats needed.
    private async void ShowMessage(string title, string message)
    {
        //  a new window object
        var messageWindow = new Window
        {
            Title = title,
            Width = 120,
            Height = 200,
            // basic stack pannel for a better handling on what i want it to look :)
            Content = new StackPanel
            {
                Margin = new Avalonia.Thickness(20),
                Spacing =  20,
                // contents that is to be passed is going here (my message)
                Children =
                {
                    new TextBlock { Text = message, TextWrapping = Avalonia.Media.TextWrapping.Wrap,},
                    new Button
                    {
                        // a simple okay button
                        Content = "Ok",
                        HorizontalAlignment = Avalonia.Layout.HorizontalAlignment.Center,
                        Width = 50
                    }
                }
            }
        }; // end of window object
        
        // had to google this, the avalonia tutorials didnt really cover this well
        // like Huh...
        var okayButtonThing = ((StackPanel)messageWindow.Content).Children[1] as Button;
        if (okayButtonThing != null)
        {
            okayButtonThing.Click += (s, e) => messageWindow.Close();
        }
        
        // note: apperently this reqires the async modifier on the parent method
        await messageWindow.ShowDialog(this);
    } // end of showMessage
    
    // this refreshed the employee output list
    //                             (on the right side :) ) 
    private void RefreshEmployeeList()
    {
        //clear and update the list(lstEmployees)
        lstEmployees.ItemsSource = null;
        lstEmployees.ItemsSource = employees.Select(e => e.GetInfo()).ToList();
        
        // update the total pay (txtTotalPay)
        decimal totalPay = employees.Sum(e => e.CalculatePay()); // calcs the value
        //                                              using CalulatePay in my Employee class
        txtTotalPay.Text = $"Total Weekly Pay: {totalPay:F2}";
    }
} // end of mainWindow