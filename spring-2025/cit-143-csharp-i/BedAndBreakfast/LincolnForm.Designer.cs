namespace BedAndBreakfast
{
    partial class LincolnForm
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
            System.ComponentModel.ComponentResourceManager resources = new System.ComponentModel.ComponentResourceManager(typeof(LincolnForm));
            BigMoneyForRoom = new Label();
            label1 = new Label();
            pictureBox1 = new PictureBox();
            ((System.ComponentModel.ISupportInitialize)pictureBox1).BeginInit();
            SuspendLayout();
            // 
            // BigMoneyForRoom
            // 
            BigMoneyForRoom.AutoSize = true;
            BigMoneyForRoom.Font = new Font("Calibri", 15F, FontStyle.Bold, GraphicsUnit.Point, 0);
            BigMoneyForRoom.Location = new Point(199, 166);
            BigMoneyForRoom.Name = "BigMoneyForRoom";
            BigMoneyForRoom.Size = new Size(201, 24);
            BigMoneyForRoom.TabIndex = 0;
            BigMoneyForRoom.Text = "this costs $1.98 a night";
            // 
            // label1
            // 
            label1.AutoSize = true;
            label1.Location = new Point(67, 123);
            label1.Name = "label1";
            label1.Size = new Size(488, 33);
            label1.TabIndex = 0;
            label1.Text = "This Room has alot of Money and Jars in it";
            // 
            // pictureBox1
            // 
            pictureBox1.Image = (Image)resources.GetObject("pictureBox1.Image");
            pictureBox1.Location = new Point(67, 193);
            pictureBox1.Name = "pictureBox1";
            pictureBox1.Size = new Size(472, 223);
            pictureBox1.SizeMode = PictureBoxSizeMode.Zoom;
            pictureBox1.TabIndex = 1;
            pictureBox1.TabStop = false;
            // 
            // LincolnForm
            // 
            AutoScaleDimensions = new SizeF(14F, 33F);
            AutoScaleMode = AutoScaleMode.Font;
            BackColor = Color.RosyBrown;
            ClientSize = new Size(611, 477);
            Controls.Add(pictureBox1);
            Controls.Add(label1);
            Controls.Add(BigMoneyForRoom);
            Font = new Font("Calibri", 20.25F, FontStyle.Bold, GraphicsUnit.Point, 0);
            ForeColor = SystemColors.ControlText;
            Margin = new Padding(6, 7, 6, 7);
            Name = "LincolnForm";
            Text = "Lincoln Room";
            ((System.ComponentModel.ISupportInitialize)pictureBox1).EndInit();
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private Label BigMoneyForRoom;
        private Label label1;
        private PictureBox pictureBox1;
    }
}