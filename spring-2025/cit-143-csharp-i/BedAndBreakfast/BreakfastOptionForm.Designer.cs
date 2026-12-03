namespace BedAndBreakfast
{
    partial class BreakfastOptionForm
    {
        /// <summary>
        /// Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        /// Clean up any resources being used.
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
        /// Required method for Designer support - do not modify
        /// the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            System.ComponentModel.ComponentResourceManager resources = new System.ComponentModel.ComponentResourceManager(typeof(BreakfastOptionForm));
            OptionsPromptLabel = new Label();
            contRadioButton = new RadioButton();
            fullRadioButton = new RadioButton();
            deluxeRadioButton = new RadioButton();
            priceLabel = new Label();
            label1 = new Label();
            pictureBox1 = new PictureBox();
            ((System.ComponentModel.ISupportInitialize)pictureBox1).BeginInit();
            SuspendLayout();
            // 
            // OptionsPromptLabel
            // 
            OptionsPromptLabel.AutoSize = true;
            OptionsPromptLabel.Font = new Font("Calibri", 20.25F, FontStyle.Bold);
            OptionsPromptLabel.Location = new Point(213, 135);
            OptionsPromptLabel.Name = "OptionsPromptLabel";
            OptionsPromptLabel.Size = new Size(333, 33);
            OptionsPromptLabel.TabIndex = 0;
            OptionsPromptLabel.Text = "Select your breakfast option";
            // 
            // contRadioButton
            // 
            contRadioButton.AutoSize = true;
            contRadioButton.Font = new Font("Calibri", 20.25F, FontStyle.Bold);
            contRadioButton.Location = new Point(213, 206);
            contRadioButton.Name = "contRadioButton";
            contRadioButton.Size = new Size(163, 37);
            contRadioButton.TabIndex = 1;
            contRadioButton.TabStop = true;
            contRadioButton.Text = "Continental";
            contRadioButton.UseVisualStyleBackColor = true;
            contRadioButton.CheckedChanged += ContRadioButton_CheckedChanged;
            // 
            // fullRadioButton
            // 
            fullRadioButton.AutoSize = true;
            fullRadioButton.Font = new Font("Calibri", 20.25F, FontStyle.Bold);
            fullRadioButton.Location = new Point(213, 249);
            fullRadioButton.Name = "fullRadioButton";
            fullRadioButton.Size = new Size(73, 37);
            fullRadioButton.TabIndex = 1;
            fullRadioButton.TabStop = true;
            fullRadioButton.Text = "Full";
            fullRadioButton.UseVisualStyleBackColor = true;
            fullRadioButton.CheckedChanged += FullRadioButton_CheckedChanged;
            // 
            // deluxeRadioButton
            // 
            deluxeRadioButton.AutoSize = true;
            deluxeRadioButton.Font = new Font("Calibri", 20.25F, FontStyle.Bold);
            deluxeRadioButton.Location = new Point(213, 292);
            deluxeRadioButton.Name = "deluxeRadioButton";
            deluxeRadioButton.Size = new Size(110, 37);
            deluxeRadioButton.TabIndex = 1;
            deluxeRadioButton.TabStop = true;
            deluxeRadioButton.Text = "Deluxe";
            deluxeRadioButton.UseVisualStyleBackColor = true;
            deluxeRadioButton.CheckedChanged += DeluxeRadioButton_CheckedChanged;
            // 
            // priceLabel
            // 
            priceLabel.AutoSize = true;
            priceLabel.Font = new Font("Calibri", 20.25F, FontStyle.Bold);
            priceLabel.Location = new Point(215, 332);
            priceLabel.Name = "priceLabel";
            priceLabel.Size = new Size(78, 33);
            priceLabel.TabIndex = 0;
            priceLabel.Text = "Price:";
            // 
            // label1
            // 
            label1.AutoSize = true;
            label1.Font = new Font("Calibri", 8.25F, FontStyle.Bold | FontStyle.Italic, GraphicsUnit.Point, 0);
            label1.Location = new Point(546, 415);
            label1.Name = "label1";
            label1.Size = new Size(251, 26);
            label1.TabIndex = 2;
            label1.Text = "For Legal Reasons,\r\n we are not responsible if you find money in your food.";
            // 
            // pictureBox1
            // 
            pictureBox1.Image = (Image)resources.GetObject("pictureBox1.Image");
            pictureBox1.Location = new Point(414, 206);
            pictureBox1.Name = "pictureBox1";
            pictureBox1.Size = new Size(352, 206);
            pictureBox1.SizeMode = PictureBoxSizeMode.StretchImage;
            pictureBox1.TabIndex = 3;
            pictureBox1.TabStop = false;
            // 
            // BreakfastOptionForm
            // 
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            BackColor = Color.Yellow;
            ClientSize = new Size(800, 450);
            Controls.Add(pictureBox1);
            Controls.Add(label1);
            Controls.Add(deluxeRadioButton);
            Controls.Add(fullRadioButton);
            Controls.Add(contRadioButton);
            Controls.Add(priceLabel);
            Controls.Add(OptionsPromptLabel);
            Name = "BreakfastOptionForm";
            Text = "BreakfastOptionForm";
            Load += BreakfastOptionForm_Load;
            ((System.ComponentModel.ISupportInitialize)pictureBox1).EndInit();
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private Label OptionsPromptLabel;
        private RadioButton contRadioButton;
        private RadioButton fullRadioButton;
        private RadioButton deluxeRadioButton;
        private Label priceLabel;
        private Label label1;
        private PictureBox pictureBox1;
    }
}