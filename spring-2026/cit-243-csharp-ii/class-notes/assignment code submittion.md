

# code
*feedback at bottom*
```C#
///////////////////////////////

/*

project must contain:

Students will:

  

- Design a base(parent)–derived(child) class hierarchy

- Implement **constructors with base(...)**, properties, and **virtual/override** methods.

- Use **polymorphism** via a List<Employee> to store different employee types.

- Build a **Windows Forms UI** with validation, events, and list display.

- Apply **input validation** and user-friendly error handling.

  

  

**Summary:** Create a base class, at least 2 derived classes, and a functional UI in Forms.

  

*/

///////

/*

Name: park jones

File Name: Program.cs

date:

What it does: acts as a payroll system for employees

*/

///////////////////////////////

  

using System;

using System.Windows.Forms;

  

// ===================================================

// PARENT CLASS

// ===================================================

// employee class base

public abstract class Employee

{

//so employee

  

// vars this made it easy... java nightmares

public string EmployeeName {get;set;}

public string Employee_ID {get;set;}

public string Employee_DPT {get;set;}

public string EmployeeHireDate {get;set;}

  

// Constructor

public Employee (string employeeName, string employee_ID, string employee_DPT, string employeeHireDate)

{

// so constructor

EmployeeName = employeeName;

Employee_ID = employee_ID;

Employee_DPT = employee_DPT;

EmployeeHireDate = employeeHireDate;

}//eo constructor

  

// ====================================

// methods

  

// CalculatePay()

public abstract decimal CalculatePay();

  

// GetInfo()

public virtual string GetInfo()

{

// so method

return $"{EmployeeName} ({Employee_ID} - {Employee_DPT} - Hired: {EmployeeHireDate})";

}

  

// ToString()

public override string ToString() => GetInfo();

}//eo parent class

  

// ======================================================

// CHILD CLASSES

// ======================================================

// HourlyEmployee child class

public class HourlyEmployee:Employee

{

// so child class

  

// vars

public decimal HourlyRate {get;set;}

public decimal HoursWorked {get;set;}

  

// contructor

public HourlyEmployee(string name, string employeeId, string department, string hireDate, decimal hourlyRate, decimal hoursWorked)

: base(name, employeeId, department, hireDate)

{

// so contructor

HourlyRate = hourlyRate;

HoursWorked = hoursWorked;

}//eo constuctor

  

// Methods

public override decimal CalculatePay()

{

//so method

decimal overtimeModifier = 1.5;

  

// if uder or on 40, return base pay, if over, calc 1.5x hourly overtime pay

if (HoursWorked <= 40)

return HoursWorked * HourlyRate;

else

{

decimal basePay = HourlyRate * 40;

decimal overtimePay = (HoursWorked - 40) * HourlyRate *overtimeModifier;

return overtimePay + basePay;

}

}//eo method

  

// get info method for base stats

public override string GetInfo()

{

// so Meethod

decimal weeklyPay = CalculatePay();

return $"Hourly: {base.GetInfo()} | Rate: {HourlyRate:F2} | Hours: {HoursWorked} | Weekly Pay: {weeklyPay:F2}";

}//eo method

}//eo child class

  

// ========================================================

// SalariedEmployee child class

public class SalariedEmployee:Employee

{

// so child class

public decimal AnnualSalary {get;set;}

  

// constructor

public SalariedEmployee(string name, string employeeId, string department, string hireDate, decimal annualSalary ): base(name, employeeId, department, hireDate)

{

// so constuctor

AnnualSalary = annualSalary;

}//eo constuctor

  

// calc pay

public override decimal CalculatePay()

{

// so method

return AnnualSalary / 52m;

}

  

// get info

public override string GetInfo()

{

// so Method

decimal weeklyPay = CalculatePay();

return $"Salaried: {base.GetInfo()} | Annual: {AnnualSalary:F2} | Weekly Pay: {weeklyPay:F2}";

}//eo method

}//eo child class

  

// ========================================================

// CommissionEmployee child class

public class CommissionEmployee:Employee

{

// so child class

public decimal BasePay {get;set;}

public decimal SalesAmount {get;set;}

public decimal CommissionRate {get;set;}

  

// constuctor

public CommissionEmployee(string name, string employeeId, string department, string hireDate, decimal basePay, decimal salesAmount, decimal commissionRate): base(name, employeeId, department, hireDate)

{

// so constuctor

BasePay = basePay;

SalesAmount = salesAmount;

CommissionRate = commissionRate;

}//eo constuctor

  

// calculate

public override decimal CalculatePay()

{

// so method

return BasePay + (SalesAmount*CommissionRate);

}

  

// get info

public override string GetInfo()

{

// so Method

decimal weeklyPay = CalculatePay();

return $"Commission: {base.GetInfo()} | Base: {BasePay:F2} | Sales: {SalesAmount:F2} | Rate: {CommissionRate:P} | Weekly Pay: {weeklyPay:F2}";

}//eo method

}//eo child class

  

// ========================================================

// WINDOWS FORMS

// ========================================================

// NOTE: I am on linux(fedora43) so i am finding solutions to get

// this to work, and idk if it'll function the

// same when i send it over :P . Partly the reason this was

// rushed and unfinished.

  

public class PayrollForm : Form

{

// so form

//============EventMethods=============

  

//===============Other=================

//constructor

public PayrollForm()

{

// form properties

this.Text = "Employee Payroll System";

this.Width = 800;

this.Height = 700;

}//eo form

[STAThread]

static void Main()

{

Application.EnableVisualStyles();

Application.Run(new PayrollForm());

}

}
```


> [!Feedback]
> Its not opening for me, it is saying it cant find your form and I dont see the form file when I click through. Also it looks like every file in your project has every class included in it including main and the forms info?  I am not sure if this is because you are coming from linux or what.  If its running on your computer would you mind making a short video demonstrating it running and briefly walking me through your code so I can grade based on that.  If you do make a video please email or message me letting me know and sending me a link (you can upload it to youtube, onedrive, or google drive and share a link) so I can grade.
