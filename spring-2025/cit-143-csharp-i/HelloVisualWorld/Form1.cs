namespace HelloVisualWorld
{
    public partial class HelloForm : Form
    {
        public HelloForm()
        {
            InitializeComponent();
        }


        private void DisplayOutputButtonClick(object sender, EventArgs e)
        {
            helloLabel.Visible = true;
            changeOutputButton.Enabled = true;
        }

        private void ChangeOutputButton_Click(object sender, EventArgs e)
        {
            helloLabel.Text = "Goodvye";
        }
    }
}
