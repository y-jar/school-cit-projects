namespace BedAndBreakfast
{
    partial class BelleWaterForm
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
            belleAireDescriptionLabel = new Label();
            belleAirePriceLabel = new Label();
            SuspendLayout();
            // 
            // belleAireDescriptionLabel
            // 
            belleAireDescriptionLabel.AutoSize = true;
            belleAireDescriptionLabel.Location = new Point(102, 129);
            belleAireDescriptionLabel.Name = "belleAireDescriptionLabel";
            belleAireDescriptionLabel.Size = new Size(462, 66);
            belleAireDescriptionLabel.TabIndex = 0;
            belleAireDescriptionLabel.Text = "The BelleWater suite has no bedrooms, \r\nfifteen baths, and a private balcony";
            // 
            // belleAirePriceLabel
            // 
            belleAirePriceLabel.AutoSize = true;
            belleAirePriceLabel.Location = new Point(136, 210);
            belleAirePriceLabel.Name = "belleAirePriceLabel";
            belleAirePriceLabel.Size = new Size(192, 33);
            belleAirePriceLabel.TabIndex = 1;
            belleAirePriceLabel.Text = "$1999 per night";
            // 
            // BelleWaterForm
            // 
            AutoScaleDimensions = new SizeF(14F, 33F);
            AutoScaleMode = AutoScaleMode.Font;
            BackColor = Color.IndianRed;
            ClientSize = new Size(674, 494);
            Controls.Add(belleAirePriceLabel);
            Controls.Add(belleAireDescriptionLabel);
            Font = new Font("Calibri", 20.25F, FontStyle.Bold, GraphicsUnit.Point, 0);
            Margin = new Padding(6, 7, 6, 7);
            Name = "BelleWaterForm";
            Text = "BelleAireForm";
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private Label belleAireDescriptionLabel;
        private Label belleAirePriceLabel;
    }
}