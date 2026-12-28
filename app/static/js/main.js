// ChatGPT (OpenAI) helped implement empty search states,
// remove stale history rows and prevent duplicate requests.

document.addEventListener('DOMContentLoaded', () => {
    console.log("DOM fully loaded and parsed");


    // ------------------- LEADS' TABLE -------------------------

    const searchInput = document.getElementById("search-leads");
    const endpoint_search = "/api/leads";

    // Create rows for search results
    function add_rows(lead_data) {
        let counter = 0;
        console.log("Started function")
        for (const lead of lead_data) {
            console.log("Started loop")
            const tableBody = document.getElementById("table-body");
            const tableRow = tableBody.insertRow(-1);
            tableRow.classList.add("generated");
            // AI helped with the prefix
            tableRow.id = `lead-row-${counter}`;
            counter = counter + 1;
            const emailCol = tableRow.insertCell(0);
            const nameCol = tableRow.insertCell(1);
            const phoneCol = tableRow.insertCell(2);
            const historyCol = tableRow.insertCell(3);


            const emailData = document.createTextNode(lead.email);
            const nameData = document.createTextNode(lead.name);
            const phoneData = document.createTextNode(lead.phone);
            const historyDiv = document.createElement("div");
            historyDiv.classList.add("d-inline-block");

            const historyButton = document.createElement("button");
            historyButton.classList.add("button-history");
            historyButton.value = lead.id;

            const historyData = document.createTextNode("History");


            emailCol.appendChild(emailData);
            nameCol.appendChild(nameData);
            phoneCol.appendChild(phoneData);

            historyButton.appendChild(historyData);
            historyDiv.appendChild(historyButton);
            historyCol.appendChild(historyDiv);

        }
    }


    function showMessage(message) {
        const row = document.getElementById("table-body").insertRow();
        row.className = "generated";
        const cell = row.insertCell();
        cell.colSpan = 4;
        cell.textContent = message;
    }

    // Function that adds a log of visits below the lead
    function add_visits(visits_data, parent) {

        const historyRow = document.createElement("tr");
        historyRow.classList.add("history-row");

        const historyData = document.createElement("td");
        historyData.classList.add("history-data");
        historyData.colSpan = 4

        const divExt = document.createElement("div");
        divExt.classList.add("div-ext");
        divExt.classList.add("p-3");

        const div = document.createElement("div");
        div.classList.add("visits-div");
        div.classList.add("p-3");

        const table = document.createElement("table");
        table.classList.add("visits-table");


        const titleRow = table.insertRow(-1);
        titleRow.classList.add("visits-head-row");

        const namedateCol = document.createElement("th");

        const namedateData = document.createTextNode("Log de Acessos:");

        namedateCol.appendChild(namedateData);

        titleRow.appendChild(namedateCol);

        table.appendChild(titleRow);
        div.appendChild(table);
        divExt.appendChild(div);
        historyData.appendChild(divExt);
        historyRow.appendChild(historyData);

        // Adapted from https://stackoverflow.com/questions/4793604/how-to-insert-an-element-after-another-element-in-javascript-without-using-a-lib
        parent.parentNode.insertBefore(historyRow, parent.nextSibling);

        for (const visit of visits_data) {
            console.log("Started loop")

            const leadRow = table.insertRow(-1);
            leadRow.classList.add("visits-row");

            const dateCol =  leadRow.insertCell(-1);
            const ssidCol = leadRow.insertCell(-1);

            const formattedDate = visit.created_at.replace("T", " ");

            const dateData = document.createTextNode(formattedDate);
            const ssidData = document.createTextNode(visit.ssid);

            dateCol.appendChild(dateData);
            ssidCol.appendChild(ssidData);

            console.log(visits_data)
        }
    }




    /* Function adapted from AI*/
    async function fetchSearch() {
        try {

            // Gets the search bar value
            const search = searchInput.value;

            // Normalizes the search value
            const params = new URLSearchParams({
                search: search
            })
            // Concatonates the endpoint with the search parameters
            const url = `${endpoint_search}?${params}`;

            // Send the request
            const response = await fetch(url);

            // Check if the HTTP status code is successful (200-299)
            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }
            if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
            }

            // Parse the data as JSON
            const data = await response.json();
            if (search !== searchInput.value) return;
            document.getElementById("table-body").replaceChildren();
            if (!data.length) {
                showMessage("No leads yet");
            } else if (data[0].error === "no_result") {
                showMessage("No result");
            } else if (data[0].error === "over_max_length") {
                showMessage("Search is limited to 100 characters");
            } else {
                add_rows(data);
                historyListener();
            }
        } catch (error) {
            // Catches network failures or errors thrown above
            console.error('Fetch failed:', error);
        }
    }




    // Function adatped from https://www.freecodecamp.org/news/javascript-debounce-example/
    // Used for waiting after every action on the searchbar before calling fetchSearch
    function debounce(func, timeout = 500){
        let timer;
        return (...args) => {
            clearTimeout(timer);
            timer = setTimeout(() => { func.apply(this, args); }, timeout);
        };
    }
    // What actually happens after the debounce
    function saveInput(){
        fetchSearch();
    }
    const processChange = debounce(() => saveInput());




    // Function that fetches the visits history of the lead
    const endpoint_history = "/api/history";

    // Function used for fetching the Log of Visits from the database (calls /api/history endpoint)
    async function fetchHistory(value, parent) {
        try {

            // Gets the search bar value
            const id = value;

            // Normalizes the search value
            const params = new URLSearchParams({
                lead_id: id
            })
            // Concatonates the endpoint with the search parameters
            const url = `${endpoint_history}?${params}`;

            // Send the request
            const response = await fetch(url);

            // Check if the HTTP status code is successful (200-299)
            if (response.redirected) {
                window.location.assign(response.url);
                return;
            }
            if (!response.ok) {
            throw new Error(`HTTP error! Status: ${response.status}`);
            }

            // Parse the data as JSON
            const data = await response.json();


            // Check for errors from the API's JSON reponse
            if (!parent.isConnected) return;
            if (data[0]["error"]) {
                console.log(data[0]["error"]);
            }
            else {
                add_visits(data, parent);
            }

        } catch (error) {
            // Catches network failures or errors thrown above
            console.error('Fetch failed:', error);
        }
    }


    // Function for the history button listener
    function historyListener() {
        const historyList = document.querySelectorAll(".button-history");

        for (const historyButton of historyList) {
            historyButton.addEventListener("click", () => {
                // AI helped with the .closest
                const parent = historyButton.closest("tr");

                const nextElement = parent.nextElementSibling;
                console.log(nextElement);
                // AI helped with .contains
                if (nextElement && nextElement.classList.contains("history-row")) {

                    console.log(nextElement);
                    // AI helped with transition
                    const divExt = nextElement.querySelector(".div-ext");
                    divExt.style.height = `${divExt.scrollHeight}px`;

                    // Forces the browser to apply the measured height now.
                    void divExt.offsetHeight;
                    // Let the browser apply that explicit starting height first.

                    divExt.addEventListener("transitionend", (event) => {
                        if (event.target === divExt && event.propertyName === "height") {
                            nextElement.remove();
                        }
                    });

                    divExt.style.height = "30px";
                    divExt.style.opacity = "0";
                }
                else {
                    historyButton.disabled = true;
                    fetchHistory(historyButton.value, parent).finally(() => {
                        historyButton.disabled = false;
                    });
                }



            });
        }
    }


    // Listens for user input inside search-leads
    const searchListener = document.querySelector("#search-leads");
    searchListener.addEventListener("input", processChange);



    // Listens for user click on History button

    historyListener();

    /*AI made the pill click listener function*/
    document.querySelectorAll("[data-open-pill]").forEach((button) => {
        button.addEventListener("click", () => {
            const pill = document.getElementById(button.dataset.openPill);
            if (!pill) return;

            pill.click();
            pill.focus();
        });
    });

})