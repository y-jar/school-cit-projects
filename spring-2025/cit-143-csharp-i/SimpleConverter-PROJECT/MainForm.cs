namespace SimpleConverter_PROJECT
{
    public partial class MainForm : Form
    {
        private const double INCHES_IN_KM = 39370.1;
        private const double INCHES_IN_MILE = 63360.0;
        private const double KM_IN_INCHES = 0.0000254;
        private const double MILE_IN_KM = 0.621371;
        private const double KM_IN_MILE = 1.60934;

        //Note, i would make more constants for the other special values, but i wouldn't know what to name them without being confused
        private string currentCategory = "";//just to keep track :)
        public MainForm()
        {
            InitializeComponent();
        }

        private void DistanceToolStripMenuItem_Click(object sender, EventArgs e)//This(And others like it) sets the data in the drop down
                                                                                //option box
        {
            currentCategory = "Distance";//updates the Catagory
            UnitComboBox.Items.Clear();//clears the contents of the list box for new conversions
            UnitComboBox.Items.AddRange(new string[] { "Inches", "Mile", "Km" });//updates the units in the combo box
                                                                                 //for the selected units (Distance)
            ComparableUnitsListBox.Items.Clear();
        }

        private void TemperatureToolStripMenuItem_Click(object sender, EventArgs e)
        {
            currentCategory = "Temperature";
            UnitComboBox.Items.Clear();
            UnitComboBox.Items.AddRange(new string[] { "F", "C", "K" });//updates the units in the combo box
            ComparableUnitsListBox.Items.Clear();
        }

        private void TimeToolStripMenuItem_Click(object sender, EventArgs e)
        {
            currentCategory = "Time";
            UnitComboBox.Items.Clear();
            UnitComboBox.Items.AddRange(new string[] { "ms", "sec", "min", "hr" });//updates the units in the combo box
            ComparableUnitsListBox.Items.Clear();
        }


        private void UnitComboBox_SelectedIndexChanged(object sender, EventArgs e)//this will update the listbox for the converrsion units, still brainstorming on error handling & the actual conversions
        {
            UpdateConvertions();
        }//end of unitcombo event index changed

        private void UserEnterBox_TextChanged(object sender, EventArgs e)//this updates when the user enters or changes the values in it
        {
            UpdateConvertions();
        }//end of UserEnterBox_TextChanged
        private void UpdateConvertions()//main method that holds all the converting logic
        {
            ComparableUnitsListBox.Items.Clear();//resets the convertion box
            double inputValue = 0;
            if (double.TryParse(UserEnterBox.Text, out inputValue))//converts user entered data to a float "inputValue"
            {
            }
            else
            {
                MessageBox.Show("Please enter a valid numeric value.", "Input Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }

            string pickedUnit = UnitComboBox.SelectedItem?.ToString();//get user input unit from the combobox
            if (string.IsNullOrEmpty(pickedUnit))
            {
                return;
            }

            ////////////////////////////////////////////the conversions... ahghhhh
            string[] pickableUnitGroup = new string[UnitComboBox.Items.Count];//holds all possible units the user can pick to convert
            UnitComboBox.Items.CopyTo(pickableUnitGroup, 0);//populates the array with the unit lable for the switch to convert

            //convert using a for loop & switches using pickedUnit as ref to help narrow with switches. updates after each iteration
            foreach (string unitTarget in pickableUnitGroup)
            {
                if (pickedUnit == unitTarget)//checking for self convertion
                {
                    ComparableUnitsListBox.Items.Add($"{inputValue:F2} {pickedUnit} is {inputValue:F2} {unitTarget}");
                    continue; // Skip to the next unitTarget
                }
                double convertedValue = 0;//final converted value, will be displayed on the comparableListBox
                bool conversionPossible = true; // Flag if any of the converting switches are finding anything that doesn't convert
                //use currentCatagory to narrow the units to convert
                switch (currentCategory)
                {
                    //Nested switchs: uses the combobox unit "pickedUnit" to find the parent unit that the user converts from,
                    //  then uses index unit "unitTarget" to act as the director for the actual convertions 
                    case "Distance":
                        switch (pickedUnit)//grabs the user selected unit to convert from and checks it to head to the next switch
                        {
                            //Measurement cases:
                            case "Inches":
                                switch (unitTarget)//Inches to..
                                {
                                    case "Mile":
                                        convertedValue = inputValue / INCHES_IN_MILE; // Inches to Miles
                                        break;
                                    case "Km":
                                        convertedValue = inputValue * KM_IN_INCHES; // Inches to Km
                                        break;
                                    default:
                                        conversionPossible = false;//shouldn't happen if correct
                                        break;
                                }
                                break;
                            case "Mile":
                                switch (unitTarget)//miles to..
                                {
                                    case "Inches":
                                        convertedValue = inputValue * INCHES_IN_MILE;//miles to inches
                                        break;
                                    case "Km":
                                        convertedValue = inputValue * KM_IN_MILE;//miles to km
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "Km":
                                switch (unitTarget)//Km to..
                                {
                                    case "Mile":
                                        convertedValue = inputValue * MILE_IN_KM;
                                        break;
                                    case "Inches":
                                        convertedValue = inputValue * INCHES_IN_KM;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                        }//end of Distance switch
                        break;

                    //NOTE: Temps are evil, i dont get the numbers, but if it works, it works.. {Insert Todd Howard Meme}
                    case "Temperature":
                        switch (pickedUnit)
                        {
                            case "F":
                                switch (unitTarget)//F to..
                                {
                                    case "C":
                                        convertedValue = (inputValue - 32) * 5.0 / 9.0;
                                        break;
                                    case "K":
                                        convertedValue = (inputValue - 32) * 5.0 / 9.0 + 273.15;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "C":
                                switch (unitTarget)//C to..
                                {
                                    case "F":
                                        convertedValue = (inputValue * 9.0 / 5.0) + 32;
                                        break;
                                    case "K":
                                        convertedValue = inputValue + 273.15;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "K":
                                switch (unitTarget)//K to..
                                {
                                    case "F":
                                        convertedValue = (inputValue - 273.15) * 9.0 / 5.0 + 32;//...
                                        break;
                                    case "C":
                                        convertedValue = inputValue - 273.15;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                        }//end of TEMPERATURE switch
                        break;


                    case "Time":
                        switch (pickedUnit)
                        {
                            case "ms":
                                switch (unitTarget)//ms to..
                                {
                                    case "sec":
                                        convertedValue = inputValue * 0.001;
                                        break;
                                    case "min":
                                        convertedValue = inputValue * 0.001 / 60.0;
                                        break;
                                    case "hr":
                                        convertedValue = inputValue * 0.001 / 3600.0;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "sec":
                                switch (unitTarget)//ms to..
                                {
                                    case "ms":
                                        convertedValue = inputValue * 1000.0;
                                        break;
                                    case "min":
                                        convertedValue = inputValue / 60.0;
                                        break;
                                    case "hr":
                                        convertedValue = inputValue / 3600.0;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "min":
                                switch (unitTarget)//min to..
                                {
                                    case "ms":
                                        convertedValue = inputValue * 60.0 * 1000.0;
                                        break;
                                    case "sec":
                                        convertedValue = inputValue * 60.0;
                                        break;
                                    case "hr":
                                        convertedValue = inputValue / 60.0;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                            case "hr":
                                switch (unitTarget)//hr to..
                                {
                                    case "ms":
                                        convertedValue = inputValue * 3600.0 * 1000.0;
                                        break;
                                    case "sec":
                                        convertedValue = inputValue * 3600.0;
                                        break;
                                    case "min":
                                        convertedValue = inputValue * 60.0;
                                        break;
                                    default:
                                        conversionPossible = false;
                                        break;
                                }
                                break;
                        }//end of TIME switch
                        break;
                    default:
                        MessageBox.Show($"unknown catagory: {currentCategory}");
                        //unknown catagory catch(if i wish to add more)
                        break;
                }//end of catagory switch.......... IM DONE CONVERTING AHHHHHHH

                //only add value if convertion was successful
                if (conversionPossible)
                {
                    string outputStringConverted = $"{inputValue}{pickedUnit} is {convertedValue:F2}{unitTarget}";
                    ComparableUnitsListBox.Items.Add(outputStringConverted);//adds the converted value to the list
                }
            }//end of conversion foreach loop
        }//end of UpdateConvertions
    }//end of class
}//end of namespace
