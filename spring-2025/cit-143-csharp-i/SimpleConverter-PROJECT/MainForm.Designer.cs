namespace SimpleConverter_PROJECT
{
    partial class MainForm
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
            UserEnterBox = new TextBox();
            UnitComboBox = new ComboBox();
            MenuConvertType = new MenuStrip();
            distanceToolStripMenuItem = new ToolStripMenuItem();
            temperatureToolStripMenuItem = new ToolStripMenuItem();
            timeToolStripMenuItem = new ToolStripMenuItem();
            ComparableUnitsListBox = new ListBox();
            ConvertedUnitsLabel = new Label();
            backgroundWorker1 = new System.ComponentModel.BackgroundWorker();
            MenuConvertType.SuspendLayout();
            SuspendLayout();
            // 
            // UserEnterBox
            // 
            UserEnterBox.BackColor = Color.Olive;
            UserEnterBox.Font = new Font("Calibri", 15.75F, FontStyle.Bold);
            UserEnterBox.ForeColor = SystemColors.ButtonHighlight;
            UserEnterBox.Location = new Point(12, 93);
            UserEnterBox.Name = "UserEnterBox";
            UserEnterBox.PlaceholderText = "Enter Data Here (ex. 1, 2.1)";
            UserEnterBox.Size = new Size(349, 33);
            UserEnterBox.TabIndex = 0;
            UserEnterBox.TextChanged += UserEnterBox_TextChanged;
            // 
            // UnitComboBox
            // 
            UnitComboBox.BackColor = Color.Olive;
            UnitComboBox.FlatStyle = FlatStyle.System;
            UnitComboBox.Font = new Font("Calibri", 15.75F, FontStyle.Bold);
            UnitComboBox.ForeColor = SystemColors.ButtonHighlight;
            UnitComboBox.FormattingEnabled = true;
            UnitComboBox.Location = new Point(367, 92);
            UnitComboBox.Name = "UnitComboBox";
            UnitComboBox.Size = new Size(129, 34);
            UnitComboBox.TabIndex = 1;
            UnitComboBox.Text = "Select Unit";
            UnitComboBox.SelectedIndexChanged += UnitComboBox_SelectedIndexChanged;
            // 
            // MenuConvertType
            // 
            MenuConvertType.BackColor = Color.Transparent;
            MenuConvertType.Font = new Font("Segoe UI", 16F, FontStyle.Bold);
            MenuConvertType.Items.AddRange(new ToolStripItem[] { distanceToolStripMenuItem, temperatureToolStripMenuItem, timeToolStripMenuItem });
            MenuConvertType.Location = new Point(0, 0);
            MenuConvertType.Name = "MenuConvertType";
            MenuConvertType.Padding = new Padding(0);
            MenuConvertType.Size = new Size(531, 34);
            MenuConvertType.TabIndex = 2;
            MenuConvertType.Text = "menuStrip1";
            // 
            // distanceToolStripMenuItem
            // 
            distanceToolStripMenuItem.Name = "distanceToolStripMenuItem";
            distanceToolStripMenuItem.Size = new Size(114, 34);
            distanceToolStripMenuItem.Text = "Distance";
            distanceToolStripMenuItem.Click += DistanceToolStripMenuItem_Click;
            // 
            // temperatureToolStripMenuItem
            // 
            temperatureToolStripMenuItem.Name = "temperatureToolStripMenuItem";
            temperatureToolStripMenuItem.Size = new Size(158, 34);
            temperatureToolStripMenuItem.Text = "Temperature";
            temperatureToolStripMenuItem.Click += TemperatureToolStripMenuItem_Click;
            // 
            // timeToolStripMenuItem
            // 
            timeToolStripMenuItem.Name = "timeToolStripMenuItem";
            timeToolStripMenuItem.Size = new Size(76, 34);
            timeToolStripMenuItem.Text = "Time";
            timeToolStripMenuItem.Click += TimeToolStripMenuItem_Click;
            // 
            // ComparableUnitsListBox
            // 
            ComparableUnitsListBox.BackColor = Color.Olive;
            ComparableUnitsListBox.Font = new Font("Calibri", 15.75F, FontStyle.Bold);
            ComparableUnitsListBox.ForeColor = SystemColors.ButtonHighlight;
            ComparableUnitsListBox.FormattingEnabled = true;
            ComparableUnitsListBox.ItemHeight = 26;
            ComparableUnitsListBox.Location = new Point(12, 155);
            ComparableUnitsListBox.Margin = new Padding(0);
            ComparableUnitsListBox.Name = "ComparableUnitsListBox";
            ComparableUnitsListBox.Size = new Size(484, 186);
            ComparableUnitsListBox.TabIndex = 3;
            // 
            // ConvertedUnitsLabel
            // 
            ConvertedUnitsLabel.AutoSize = true;
            ConvertedUnitsLabel.BackColor = Color.Olive;
            ConvertedUnitsLabel.Font = new Font("Calibri", 15.75F, FontStyle.Bold);
            ConvertedUnitsLabel.ForeColor = SystemColors.ButtonHighlight;
            ConvertedUnitsLabel.Location = new Point(12, 129);
            ConvertedUnitsLabel.Name = "ConvertedUnitsLabel";
            ConvertedUnitsLabel.Size = new Size(152, 26);
            ConvertedUnitsLabel.TabIndex = 4;
            ConvertedUnitsLabel.Text = "Converted Units";
            // 
            // MainForm
            // 
            AutoScaleDimensions = new SizeF(7F, 15F);
            AutoScaleMode = AutoScaleMode.Font;
            BackgroundImage = Properties.Resources.BaseBkrnd;
            BackgroundImageLayout = ImageLayout.Stretch;
            ClientSize = new Size(531, 647);
            Controls.Add(ConvertedUnitsLabel);
            Controls.Add(ComparableUnitsListBox);
            Controls.Add(UnitComboBox);
            Controls.Add(UserEnterBox);
            Controls.Add(MenuConvertType);
            DoubleBuffered = true;
            MainMenuStrip = MenuConvertType;
            Name = "MainForm";
            Text = "SimpleConverter";
            TransparencyKey = Color.LightPink;
            MenuConvertType.ResumeLayout(false);
            MenuConvertType.PerformLayout();
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion

        private TextBox UserEnterBox;
        private ComboBox UnitComboBox;
        private MenuStrip MenuConvertType;
        private ToolStripMenuItem distanceToolStripMenuItem;
        private ToolStripMenuItem temperatureToolStripMenuItem;
        private ToolStripMenuItem timeToolStripMenuItem;
        private ListBox ComparableUnitsListBox;
        private Label ConvertedUnitsLabel;
        private System.ComponentModel.BackgroundWorker backgroundWorker1;
    }
}
