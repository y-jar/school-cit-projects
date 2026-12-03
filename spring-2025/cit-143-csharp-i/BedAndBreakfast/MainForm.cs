namespace BedAndBreakfast
{
    public partial class ParksForm : Form
    {
        public ParksForm()
        {
            InitializeComponent();
        }

        private void BelleAireCheckBox_CheckedChanged(object sender, EventArgs e)
        {
            if (BelleAireCheckBox.Checked)
            {
                BelleWaterForm belleAireForm = new BelleWaterForm();//starts form obj
                belleAireForm.ShowDialog();//shows the form
                BelleAireCheckBox.Checked = false;//uncheck the box for cleaner look
            }
        }

        private void LincolnCheckBox_CheckedChanged(object sender, EventArgs e)
        {
            if (lincolnCheckBox.Checked)
            {
                LincolnForm lincolnForm = new LincolnForm();
                lincolnForm.ShowDialog();
                lincolnCheckBox.Checked = false;
            }
        }

        private void MealButton_Click(object sender, EventArgs e)
        {
            BreakfastOptionForm breakfastForm = new BreakfastOptionForm();
            breakfastForm.ShowDialog();
        }
    }
}
