<?php include 'header.php'; ?>

<script src="js/state-page-scripts.js"></script>

<!-- start of body -->
<header>
    <!-- start of header for all links? no clue -->
        <h1>State Page</h1>
</header>

<!-- input for user -->
<input type="text" id="stateCode" placeholder="Enter state Abbreviation/code">

<!-- Button to trigger the JavaScript function for the 'enter' -->
<button onclick="state_checker()">Enter</button>

<!-- display the answer here -->
<div id="result"></div>

<?php include 'footer.php' ?>