namespace HelloVisualWorld
{
    partial class HelloForm
    {
        /// <summary>
        ///  Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        ///  Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        ///  Required method for Designer support - do not modify
        ///  the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            DisplayOutputButton = new Button();
            helloLabel = new Label();
            ChangeOutputButton = new Button();
            SuspendLayout();
            // 
            // DisplayOutputButton
            // 
            DisplayOutputButton.Location = new Point(80, 50);
            DisplayOutputButton.Name = "DisplayOutputButton";
            DisplayOutputButton.Size = new Size(121, 79);
            DisplayOutputButton.TabIndex = 0;
            DisplayOutputButton.Text = "Click here";
            DisplayOutputButton.UseVisualStyleBackColor = true;
            DisplayOutputButton.Click += DisplayOutputButton_Click;
            // 
            // helloLabel
            // 
            helloLabel.AutoSize = true;
            helloLabel.Location = new Point(80, 140);
            helloLabel.Name = "helloLabel";
            helloLabel.Size = new Size(110, 15);
            helloLabel.TabIndex = 1;
            helloLabel.Text = "Hello, Visual World!";
            helloLabel.Visible = false;
            // 
            // ChangeOutputButton
            // 
            ChangeOutputButton.Enabled = false;
            ChangeOutputButton.Location = new Point(80, 195);
            ChangeOutputButton.Name = "ChangeOutputButton";
            ChangeOutputButton.Size = new Size(121, 47);
            ChangeOutputButton.TabIndex = 2;
            ChangeOutputButton.Text = "Click me last";
            ChangeOutputButton.UseVisualStyleBackColor = true;
            ChangeOutputButton.Click += ChangeOutputButton_Click;
            // 
            // HelloForm
            // 
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            ClientSize = new Size(800, 450);
            Controls.Add(ChangeOutputButton);
            Controls.Add(helloLabel);
            Controls.Add(DisplayOutputButton);
            Name = "HelloForm";
            Text = "Hello Visual World";
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private Button DisplayOutputButton;
        private Label helloLabel;
        private Button ChangeOutputButton;
    }
}
