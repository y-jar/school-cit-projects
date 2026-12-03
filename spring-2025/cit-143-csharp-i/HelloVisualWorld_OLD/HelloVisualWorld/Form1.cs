namespace HelloVisualWorld
{
    public partial class HelloForm : Form
    {
        public HelloForm()
        {
            InitializeComponent();
        }

        private void DisplayOutputButton_Click(object sender, EventArgs e)
        {
            helloLabel.Visible = true;
            ChangeOutputButton.Enabled = true;
        }

        private void ChangeOutputButton_Click(object sender, EventArgs e)
        {
            helloLabel.Text = "Goodbye";
        }
    }
}
