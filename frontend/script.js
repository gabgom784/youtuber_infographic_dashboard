const youtubeAnnouncement = document.getElementById("youtubeAnnouncment");
const youtuberSearchButton = document.getElementById("youtuberSearchButton");

youtuberSearchButton.addEventListener("click", () => {
    const youtuberName = document.getElementById("youtuberInput").value;
    if(!youtuberName){
        alert("Please enter a youtuber channel");
    }
    getInformation(youtuberName);
    


})

async function getInformation(youtuberName){
    const res = await fetch(`http://127.0.0.1:5000/api/youtuber/${youtuberName}/stats`);
    const data = await res.json();

    youtubeAnnouncement.innerText = `Here are the stats for ${youtuberName}`;

    const subscribers = data.subscribers;
    const views = data.views;
    const number_of_videos = data.videos;
    const description = data.description;
    const thumbnail = data.thumbnail;

    document.getElementById("Subscribers").innerHTML = "";
    document.getElementById("Views").innerHTML = "";
    document.getElementById("NumVideos").innerHTML = "";
    document.getElementById("channel-description").innerHTML = "";
    document.getElementById("channel-thumbnail").src = "";



    document.getElementById("Subscribers").innerHTML += ` ${subscribers}`;
    document.getElementById("Views").innerHTML += ` ${views}`;
    document.getElementById("NumVideos").innerHTML += ` ${number_of_videos}`;
    document.getElementById("channel-description").innerHTML += ` ${description}`;
    document.getElementById("channel-thumbnail").src = thumbnail;

    const country = data.country;

    // This is for showing the country that the youtuber is from
    document.getElementById("channel-description").innerHTML = description;

    if (country && country !== "Unknown") {
        const flagUrl = `https://flagcdn.com/48x36/${country.toLowerCase()}.png`;
        document.getElementById("channel-flag").src = flagUrl;
        document.getElementById("channel-flag").alt = country;
        document.getElementById("channel-country").innerText = country;
    } else {
        document.getElementById("channel-country").innerText = "Country not available";
    }

    
    getLatestVideos(youtuberName);
    getTopVideo(youtuberName);
    showVideoStatsChar(youtuberName);
}

async function getLatestVideos(youtuberName){
    const res = await fetch(`http://127.0.0.1:5000/api/youtuber/${youtuberName}/latest_videos`);
    const data = await res.json();

    const container = document.getElementById("latest-videos-container");
    container.innerHTML = "";

    data.forEach(video => {
        const videoCard = document.createElement("div");
        videoCard.classList.add("video-card");

        videoCard.innerHTML = `
        <a href="https://www.youtube.com/watch?v=${video.videoId}" target="_blank">
                <img src="${video.thumbnail}" alt="${video.title}">
                <h4>${video.title}</h4>
                <p>${new Date(video.publishedAt).toLocaleDateString()}</p>
            </a>
        `;
        container.appendChild(videoCard);
    });
}

async function getTopVideo(youtuberName){
    const encodedName = encodeURIComponent(youtuberName);
    const res = await fetch(`http://127.0.0.1:5000/api/youtuber/${encodedName}/top_video`);
    
    const video = await res.json();

    const container = document.getElementById("top-video-container");
    container.innerHTML = "";

    const videoCard = document.createElement("div");
    videoCard.classList.add("video-card");

    videoCard.innerHTML = `
        <a href="https://www.youtube.com/watch?v=${video.videoId}" target="_blank">
                <img src="${video.thumbnail}" alt="${video.title}">
                <h4>${video.title}</h4>
                <p>${new Date(video.publishedAt).toLocaleDateString()}</p>
            </a>
        `;
    container.appendChild(videoCard);
}

//This is for the dark mode button
const darkModeButton = document.getElementById("darkModeToggle");
darkModeButton.addEventListener("click", () => {
    document.body.classList.toggle("dark-mode");

    if(document.body.classList.contains("dark-mode")) {
        darkModeButton.innerText = "☀️ Light Mode";
    } else {
        darkModeButton.innerText = "🌙 Dark Mode"
    }
})

//This is for the export button
const exportButton = document.getElementById("exportButton");
exportButton.addEventListener("click", () => {
    let youtuberName = document.getElementById("youtuberInput").value;
    if(!youtuberName){
        alert("Please enter a youtuber channel name");
        return;
    }
    window.location.href = `http://127.0.0.1:5000/api/youtuber/${youtuberName}/export_stats`;
})


//This is for loading in the chart of the latest 20 videos
let videosChart = null;
let videoDataList = null;  //I store these globally so I can update them everytime I change the metric I want to see

async function showVideoStatsChar(youtuberName){
    const res = await fetch(`http://127.0.0.1:5000/api/youtuber/${youtuberName}/latest_videos_stats`);
    videoDataList = await res.json();

    renderChart(videoDataList, "views");
}

document.getElementById("metric-select").addEventListener("change", (e) => {
    const selectedMetric = e.target.value;
    renderChart(videoDataList, selectedMetric); 
});

function renderChart(videoData, metric="views") {
    const ctx = document.getElementById("viewsChart").getContext("2d");

    const labels = videoData.map(v =>
        v.title.length > 20 ? v.title.substring(0, 20) + "..." : v.title
    );

    const dataValues = videoData.map(v => {
        if(metric === "views") return parseInt(v.views) || 0;
        if(metric === "likes") return parseInt(v.likes) || 0;
        if(metric === "comments") return parseInt(v.comments) || 0;
    })

    document.querySelector("#video-chart h3").innerText = "";
    document.querySelector("#video-chart h3").innerText = "Latest 20 Videos - " + metric;
    
    if(videosChart){
        videosChart.destroy();
    }

    videosChart = new Chart(ctx, {
        type: "bar",
        data: {
            labels: labels,
            datasets: [{
                label: metric,
                data: dataValues,
                backgroundColor: "rgba(244, 7, 7, 0.6)",
                borderColor: "rgba(54, 162, 235, 1)",
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.raw.toLocaleString(); 
                        }
                    }
                }
            },
            scales: {
                x: { ticks: { display: true } }, 
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString();
                        }
                    }
                }
            }
        }
    });
}
/////////////////////////////////////////
/////This is for saving the youtubers////
/////////////////////////////////////////
document.getElementById("saveYoutuberBtn").addEventListener("click", () => {
    let youtuberName = document.getElementById("youtuberInput").value;
    if(!youtuberName){
        alert("Please enter a youtuber");
    }
    saveYoutuber(youtuberName);
});

async function fetchSavedYoutubers() {
    const res = await fetch("/api/saved_youtubers");
    const saved = await res.json();
    renderSavedYoutubers(saved);
}

function renderSavedYoutubers(saved) {
    const list = document.getElementById("savedList");
    list.innerHTML = "";

    saved.forEach(name => {
        let li = document.createElement("li");
        li.textContent = name + " ";

        let viewBtn = document.createElement("button");
        viewBtn.innerText = "View";
        viewBtn.onclick = () => loadYoutuber(name);

        let removeBtn = document.createElement("button"); //Here is the functionality in order to delete the youtuber from there.
        removeBtn.innerText = "Remove";
        removeBtn.onclick = async () => {
            await fetch(`/api/delete_saved_youtubers/${name}`, { method: "DELETE" });
            fetchSavedYoutubers();
        };

        li.appendChild(viewBtn);
        li.appendChild(removeBtn);
        list.appendChild(li);
    });
}

async function saveYoutuber(name) {
    await fetch("/api/saved_youtubers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name })
    });
    fetchSavedYoutubers();
}

function loadYoutuber(youtuberName){
    document.getElementById("youtuberInput").value = youtuberName;
    getInformation(youtuberName);
}



// Load on startup
window.onload = () => {
    fetchSavedYoutubers();
};

