namespace Project_JonesPark
{
    partial class TaskForm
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
            components = new System.ComponentModel.Container();
            System.ComponentModel.ComponentResourceManager resources = new System.ComponentModel.ComponentResourceManager(typeof(TaskForm));
            btnStart_Stop = new Button();
            taskListBox = new CheckedListBox();
            stopwatch = new System.Windows.Forms.Timer(components);
            btnReset = new Button();
            stopwatchLbl = new TextBox();
            txtTime = new Label();
            btnAddTask = new Button();
            btnRemoveTask = new Button();
            taskTextBox = new TextBox();
            label1 = new Label();
            btnRestoreSavedTasks = new Button();
            btnSaveTasks = new Button();
            btnResetTasks = new Button();
            taskCatagoryLbl = new Label();
            SuspendLayout();
            // 
            // btnStart_Stop
            // 
            btnStart_Stop.AutoSizeMode = AutoSizeMode.GrowAndShrink;
            btnStart_Stop.CausesValidation = false;
            btnStart_Stop.Font = new Font("Calibri", 14.25F, FontStyle.Regular, GraphicsUnit.Point, 0);
            btnStart_Stop.Location = new Point(19, 120);
            btnStart_Stop.Margin = new Padding(4, 5, 4, 5);
            btnStart_Stop.Name = "btnStart_Stop";
            btnStart_Stop.Size = new Size(130, 57);
            btnStart_Stop.TabIndex = 4;
            btnStart_Stop.Text = "Start";
            btnStart_Stop.UseVisualStyleBackColor = true;
            btnStart_Stop.Click += btnStart_Stop_Click;
            // 
            // taskListBox
            // 
            taskListBox.FormattingEnabled = true;
            taskListBox.Location = new Point(240, 112);
            taskListBox.Margin = new Padding(4, 5, 4, 5);
            taskListBox.Name = "taskListBox";
            taskListBox.Size = new Size(331, 186);
            taskListBox.TabIndex = 5;
            // 
            // stopwatch
            // 
            stopwatch.Tick += stopwatch_Tick;
            // 
            // btnReset
            // 
            btnReset.Location = new Point(45, 185);
            btnReset.Name = "btnReset";
            btnReset.Size = new Size(81, 35);
            btnReset.TabIndex = 6;
            btnReset.Text = "Reset";
            btnReset.UseVisualStyleBackColor = true;
            btnReset.Click += btnReset_Click;
            // 
            // stopwatchLbl
            // 
            stopwatchLbl.BackColor = Color.FromArgb(192, 192, 255);
            stopwatchLbl.Font = new Font("Calibri", 15F, FontStyle.Regular, GraphicsUnit.Point, 0);
            stopwatchLbl.Location = new Point(10, 73);
            stopwatchLbl.Name = "stopwatchLbl";
            stopwatchLbl.Size = new Size(154, 32);
            stopwatchLbl.TabIndex = 8;
            stopwatchLbl.Text = "Stopwatch Timer";
            // 
            // txtTime
            // 
            txtTime.AutoSize = true;
            txtTime.Font = new Font("Calibri", 26.25F, FontStyle.Regular, GraphicsUnit.Point, 0);
            txtTime.Location = new Point(10, 235);
            txtTime.Name = "txtTime";
            txtTime.Size = new Size(144, 42);
            txtTime.TabIndex = 9;
            txtTime.Text = "00:00.00";
            // 
            // btnAddTask
            // 
            btnAddTask.Font = new Font("Calibri", 18F, FontStyle.Bold, GraphicsUnit.Point, 0);
            btnAddTask.Location = new Point(199, 112);
            btnAddTask.Name = "btnAddTask";
            btnAddTask.Size = new Size(34, 76);
            btnAddTask.TabIndex = 10;
            btnAddTask.Text = "+";
            btnAddTask.UseVisualStyleBackColor = true;
            btnAddTask.Click += btnAddTask_Click;
            // 
            // btnRemoveTask
            // 
            btnRemoveTask.Font = new Font("Calibri", 20F, FontStyle.Bold, GraphicsUnit.Point, 0);
            btnRemoveTask.Location = new Point(199, 222);
            btnRemoveTask.Name = "btnRemoveTask";
            btnRemoveTask.Size = new Size(34, 76);
            btnRemoveTask.TabIndex = 10;
            btnRemoveTask.Text = "-";
            btnRemoveTask.UseVisualStyleBackColor = true;
            btnRemoveTask.Click += btnRemoveTask_Click;
            // 
            // taskTextBox
            // 
            taskTextBox.Location = new Point(270, 73);
            taskTextBox.MaxLength = 19;
            taskTextBox.Name = "taskTextBox";
            taskTextBox.Size = new Size(301, 31);
            taskTextBox.TabIndex = 11;
            taskTextBox.KeyDown += taskTextBox_KeyDown;
            // 
            // label1
            // 
            label1.AutoSize = true;
            label1.Font = new Font("Calibri", 11F, FontStyle.Regular, GraphicsUnit.Point, 0);
            label1.Location = new Point(177, 80);
            label1.Name = "label1";
            label1.Size = new Size(87, 18);
            label1.TabIndex = 12;
            label1.Text = "Enter here>>";
            // 
            // btnRestoreSavedTasks
            // 
            btnRestoreSavedTasks.Location = new Point(383, 306);
            btnRestoreSavedTasks.Name = "btnRestoreSavedTasks";
            btnRestoreSavedTasks.Size = new Size(188, 38);
            btnRestoreSavedTasks.TabIndex = 13;
            btnRestoreSavedTasks.Text = "Restore Saved Tasks";
            btnRestoreSavedTasks.UseVisualStyleBackColor = true;
            btnRestoreSavedTasks.Click += btnRestoreSavedTasks_Click;
            // 
            // btnSaveTasks
            // 
            btnSaveTasks.Location = new Point(240, 306);
            btnSaveTasks.Name = "btnSaveTasks";
            btnSaveTasks.Size = new Size(137, 38);
            btnSaveTasks.TabIndex = 14;
            btnSaveTasks.Text = "Save";
            btnSaveTasks.UseVisualStyleBackColor = true;
            btnSaveTasks.Click += btnSaveTasks_Click;
            // 
            // btnResetTasks
            // 
            btnResetTasks.Location = new Point(156, 306);
            btnResetTasks.Name = "btnResetTasks";
            btnResetTasks.Size = new Size(75, 39);
            btnResetTasks.TabIndex = 15;
            btnResetTasks.Text = "Clear";
            btnResetTasks.UseVisualStyleBackColor = true;
            btnResetTasks.Click += btnResetTasks_Click;
            // 
            // taskCatagoryLbl
            // 
            taskCatagoryLbl.AutoSize = true;
            taskCatagoryLbl.BackColor = Color.FromArgb(192, 192, 255);
            taskCatagoryLbl.BorderStyle = BorderStyle.FixedSingle;
            taskCatagoryLbl.FlatStyle = FlatStyle.System;
            taskCatagoryLbl.Font = new Font("Calibri", 24F, FontStyle.Regular, GraphicsUnit.Point, 0);
            taskCatagoryLbl.Location = new Point(270, 20);
            taskCatagoryLbl.Name = "taskCatagoryLbl";
            taskCatagoryLbl.Size = new Size(208, 41);
            taskCatagoryLbl.TabIndex = 16;
            taskCatagoryLbl.Text = "Task Organiser";
            taskCatagoryLbl.TextAlign = ContentAlignment.TopCenter;
            // 
            // TaskForm
            // 
            AutoScaleDimensions = new SizeF(10F, 23F);
            AutoScaleMode = AutoScaleMode.Font;
            BackColor = Color.RoyalBlue;
            ClientSize = new Size(584, 357);
            Controls.Add(taskCatagoryLbl);
            Controls.Add(btnResetTasks);
            Controls.Add(btnSaveTasks);
            Controls.Add(btnRestoreSavedTasks);
            Controls.Add(label1);
            Controls.Add(taskTextBox);
            Controls.Add(btnRemoveTask);
            Controls.Add(btnAddTask);
            Controls.Add(txtTime);
            Controls.Add(stopwatchLbl);
            Controls.Add(btnReset);
            Controls.Add(taskListBox);
            Controls.Add(btnStart_Stop);
            Font = new Font("Calibri", 14.25F, FontStyle.Regular, GraphicsUnit.Point, 0);
            Icon = (Icon)resources.GetObject("$this.Icon");
            Margin = new Padding(4, 5, 4, 5);
            Name = "TaskForm";
            Text = "TasksToDo";
            FormClosing += TaskForm_FormClosing;
            ResumeLayout(false);
            PerformLayout();
        }

        #endregion
        private Button btnStart_Stop;
        private CheckedListBox taskListBox;
        private System.Windows.Forms.Timer stopwatch;
        private Button btnReset;
        private TextBox stopwatchLbl;
        private Label txtTime;
        private Button btnAddTask;
        private Button btnRemoveTask;
        private TextBox taskTextBox;
        private Label label1;
        private Button btnRestoreSavedTasks;
        private Button btnSaveTasks;
        private Button btnResetTasks;
        private Label taskCatagoryLbl;
    }
}
