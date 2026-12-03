/////////////////////////////////////:Start://///////////////////////////////////
///
using System.Diagnostics;
namespace Project_JonesPark
{
    public partial class TaskForm : Form
    {
        //vars
        private int elapsedTime;

        public TaskForm()
        {
            InitializeComponent();
        }

        /////////////////////////////////////:Timer://///////////////////////////////////
        //initinaize the stopwatch with all the configs needed(need to learn how)
        private void InitializeTimer()
        {
            //ten milsec
            stopwatch.Interval = 10;

        }

        //button to start the timer and stop 
        private void btnStart_Stop_Click(object sender, EventArgs e)
        {
            //will add ifstatment
            if (btnStart_Stop.Text == "Start")
            {
                //start timer
                btnStart_Stop.Text = "Stop";
                stopwatch.Start();
            }
            else
            {
                //End Timer
                btnStart_Stop.Text = "Start";
                stopwatch.Stop();
            }
        }

        //this will set the text on the txtTime label
        private void stopwatch_Tick(object sender, EventArgs e)
        {
            //set the times
            elapsedTime += stopwatch.Interval;
            int minutes = (elapsedTime / 60000) % 60;
            int seconds = (elapsedTime / 1000) % 60;
            int milliseconds = (elapsedTime / 10) % 100;

            txtTime.Text = $"{minutes:D2}:{seconds:D2}.{milliseconds:D2}";
        }

        //Reset button
        private void btnReset_Click(object sender, EventArgs e)
        {
            //stop the timer, and then reset the time displayed
            stopwatch.Stop();
            txtTime.Text = "00:00.00";
            btnStart_Stop.Text = "Start";
        }
        /////////////////////////////////////:End://///////////////////////////////////
        /////////////////////////////////////:task buttons://///////////////////////////////////
        private void btnAddTask_Click(object sender, EventArgs e)
        {
            //
            addTaskW();
        }
        private void btnRemoveTask_Click(object sender, EventArgs e)
        {
            //remove the oldest created tasks in the taskListBox one by one after each click
            if (taskListBox.Items.Count > 0)
            {
                //remove one by one
                taskListBox.Items.RemoveAt(0);
            }
            else { MessageBox.Show("No items to remove."); }
        }

        private void taskTextBox_KeyDown(object sender, KeyEventArgs e)
        {
            //if user enters the key "Enter" it will enter the data
            if (e.KeyCode == Keys.Enter)
            {
                addTaskW();
                e.SuppressKeyPress = true;
            }
        }

        private void btnRestoreSavedTasks_Click(object sender, EventArgs e)
        {
            //
            RestoreTasksFromFile("savedNotes.txt");
        }

        private void btnSaveTasks_Click(object sender, EventArgs e)
        {
            //
            SaveTasksToFile("savedNotes.txt");
        }

        private void btnResetTasks_Click(object sender, EventArgs e)
        {
            //this will clear the taskListBox
            ResetListBox();
        }
        /////////////////////////////////////:End://///////////////////////////////////
        /////////////////////////////////////:MultiMethods :P ://///////////////////////////////////
        private void addTaskW()
        {
            //gather the data from taskTextBox into the list box
            string newTask = taskTextBox.Text;
            //if there is a valid input for a new task
            if (!string.IsNullOrEmpty(newTask))
            {
                //add new task and clear the tasktextbox
                taskListBox.Items.Add(newTask);
                taskTextBox.Clear();
            }
            else
            {
                //give prompt
                MessageBox.Show("please enter a valid entry into the text box.");
            }
        }

        private void SaveTasksToFile(string fileName)
        {
            //
            using (StreamWriter streamWriter = new StreamWriter(fileName))
            {
                foreach (var task in taskListBox.Items)
                {
                    //add into the file
                    streamWriter.WriteLine(task.ToString());
                }
            }
        }
        
        private void RestoreTasksFromFile(string fileName)
        {
            //
            if (File.Exists(fileName))
            {
                //
                using (StreamReader reader = new StreamReader(fileName))
                {
                    string line;
                    while ((line = reader.ReadLine()) != null)//add task each valid line
                    {
                        taskListBox.Items.Add(line);
                    }
                }
            }
            else
            {
                //if not found :P
                MessageBox.Show("File not found.");
            }
        }
        private void ResetListBox()
        {
            taskListBox.Items.Clear();
        }
        /////////////////////////////////////:Extra://///////////////////////////////////

        private void TaskForm_FormClosing(object sender, FormClosingEventArgs e)
        {
            //on exiting
            SaveTasksToFile("savedNotes.txt");
        }
        //
    }
}
