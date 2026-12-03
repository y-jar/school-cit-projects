namespace EmployeePayrollApp;


// ===================================================
//                  PARENT CLASS
// ===================================================
// employee class base

public abstract class Employee
{
    //so employee

    // vars this made it easy... java nightmares
    public string EmployeeName {get;set;}
    public string EmployeeId {get;set;}
    public string EmployeeDpt {get;set;}
    public string EmployeeHireDate {get;set;}

    // Constructor
    public Employee (string employeeName, string employeeId, string employeeDpt, string employeeHireDate)
    {
        // so constructor
        EmployeeName = employeeName;
        EmployeeId = employeeId;
        EmployeeDpt = employeeDpt;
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
        return $"{EmployeeName} ({EmployeeId} - {EmployeeDpt} - Hired: {EmployeeHireDate})";
    }

    // ToString()
    public override string ToString() => GetInfo();
}//eo parent class

// ======================================================
//                      CHILD CLASSES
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
        decimal overtimeModifier = 1.5m;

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
//  SalariedEmployee child class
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
//                      WINDOWS FORMS
// ========================================================
// NOTE: I am on linux(fedora43) so i am finding solutions to get 
//      this to work, and idk if it'll function the 
//      same when i send it over :P . Partly the reason this was
//      rushed and unfinished. 