namespace BedAndBreakfast
{
    partial class ParksForm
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
            welcomeLabel = new Label();
            rateLabel = new Label();
            BelleAireCheckBox = new CheckBox();
            lincolnCheckBox = new CheckBox();
            mealButton = new Button();
            SuspendLayout();
            // 
            // welcomeLabel
            // 
            welcomeLabel.AutoSize = true;
            welcomeLabel.Font = new Font("Calibri", 27.75F, FontStyle.Bold, GraphicsUnit.Point, 0);
            welcomeLabel.Location = new Point(162, 105);
            welcomeLabel.Name = "welcomeLabel";
            welcomeLabel.Size = new Size(472, 45);
            welcomeLabel.TabIndex = 0;
            welcomeLabel.Text = "Welcome to Park’s Safe Hotel";
            // 
            // rateLabel
            // 
            rateLabel.AutoSize = true;
            rateLabel.Font = new Font("Calibri", 20F, FontStyle.Bold);
            rateLabel.Location = new Point(284, 180);
            rateLabel.Name = "rateLabel";
            rateLabel.Size = new Size(188, 33);
            rateLabel.TabIndex = 0;
            rateLabel.Text = "Check our rates";
            // 
            // BelleAireCheckBox
            // 
            BelleAireCheckBox.AutoSize = true;
            BelleAireCheckBox.Font = new Font("Calibri", 15F, FontStyle.Bold);
            BelleAireCheckBox.Location = new Point(192, 228);
            BelleAireCheckBox.Name = "BelleAireCheckBox";
            BelleAireCheckBox.Size = new Size(156, 28);
            BelleAireCheckBox.TabIndex = 1;
            BelleAireCheckBox.Text = "Belle Aire Suite";
            BelleAireCheckBox.UseVisualStyleBackColor = true;
            BelleAireCheckBox.CheckedChanged += BelleAireCheckBox_CheckedChanged;
            // 
            // lincolnCheckBox
            // 
            lincolnCheckBox.AutoSize = true;
            lincolnCheckBox.BackColor = SystemColors.GradientActiveCaption;
            lincolnCheckBox.Font = new Font("Calibri", 15F, FontStyle.Bold);
            lincolnCheckBox.Location = new Point(384, 228);
            lincolnCheckBox.Name = "lincolnCheckBox";
            lincolnCheckBox.Size = new Size(142, 28);
            lincolnCheckBox.TabIndex = 1;
            lincolnCheckBox.Text = "Lincoln Room";
            lincolnCheckBox.UseVisualStyleBackColor = false;
            lincolnCheckBox.CheckedChanged += LincolnCheckBox_CheckedChanged;
            // 
            // mealButton
            // 
            mealButton.Font = new Font("Calibri", 21.75F, FontStyle.Bold, GraphicsUnit.Point, 0);
            mealButton.Location = new Point(275, 262);
            mealButton.Name = "mealButton";
            mealButton.Size = new Size(197, 80);
            mealButton.TabIndex = 2;
            mealButton.Text = "Click for \r\nMeal Options";
            mealButton.TextAlign = ContentAlignment.TopLeft;
            mealButton.UseVisualStyleBackColor = true;
            mealButton.Click += MealButton_Click;
            // 
            // ParksForm
            // 
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            BackColor = SystemColors.GradientActiveCaption;
            ClientSize = new Size(800, 450);
            Controls.Add(mealButton);
            Controls.Add(lincolnCheckBox);
            Controls.Add(BelleAireCheckBox);
            Controls.Add(rateLabel);
            Controls.Add(welcomeLabel);
            Name = "ParksForm";
            Text = "Park’s Bed and Breakfast";
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private Label welcomeLabel;
        private Label rateLabel;
        private CheckBox BelleAireCheckBox;
        private CheckBox lincolnCheckBox;
        private Button mealButton;
    }
}
