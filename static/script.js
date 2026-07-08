const grid = document.querySelector("#coffee-grid");
const statusMessage = document.querySelector("#status-message");
const totalVotes = document.querySelector("#total-votes");
const template = document.querySelector("#coffee-card-template");

const voteLocks = new Set();

function setStatus(message, isError = false) {
    statusMessage.textContent = message;
    statusMessage.classList.toggle("is-error", isError);
}

function updateTotalVotes() {
    const total = [...document.querySelectorAll("[data-votes]")].reduce((sum, node) => {
        return sum + Number(node.dataset.votes || 0);
    }, 0);
    totalVotes.textContent = total.toLocaleString();
}

function renderCoffees(coffees) {
    grid.innerHTML = "";
    grid.setAttribute("aria-busy", "false");

    if (!coffees.length) {
        grid.innerHTML = '<p class="empty-state">No coffees are available yet.</p>';
        updateTotalVotes();
        return;
    }

    const fragment = document.createDocumentFragment();

    coffees.forEach((coffee) => {
        const card = template.content.firstElementChild.cloneNode(true);
        const image = card.querySelector("img");
        const title = card.querySelector("h3");
        const description = card.querySelector("p");
        const voteNumber = card.querySelector(".vote-count__number");
        const voteCount = card.querySelector(".vote-count");
        const button = card.querySelector("button");

        card.dataset.id = coffee.id;
        image.src = coffee.image_url;
        image.alt = `${coffee.name} coffee`;
        title.textContent = coffee.name;
        description.textContent = coffee.description;
        voteNumber.textContent = Number(coffee.votes).toLocaleString();
        voteCount.dataset.votes = coffee.votes;
        button.dataset.id = coffee.id;
        button.setAttribute("aria-label", `Vote for ${coffee.name}`);

        button.addEventListener("click", () => voteForCoffee(coffee.id, card));
        fragment.appendChild(card);
    });

    grid.appendChild(fragment);
    updateTotalVotes();
}

async function loadCoffees() {
    grid.setAttribute("aria-busy", "true");
    setStatus("Loading coffees...");

    try {
        const response = await fetch("/coffees");
        if (!response.ok) {
            throw new Error("Coffee list could not be loaded.");
        }

        const coffees = await response.json();
        renderCoffees(coffees);
        setStatus(`${coffees.length} coffees ready`);
    } catch (error) {
        grid.setAttribute("aria-busy", "false");
        grid.innerHTML = '<p class="empty-state">We could not load the coffee list. Please refresh the page.</p>';
        setStatus(error.message || "Something went wrong.", true);
    }
}

async function voteForCoffee(id, card) {
    if (voteLocks.has(id)) {
        return;
    }

    const button = card.querySelector("button");
    const voteNumber = card.querySelector(".vote-count__number");
    const voteCount = card.querySelector(".vote-count");

    voteLocks.add(id);
    button.disabled = true;
    setStatus("Saving vote...");

    try {
        const response = await fetch(`/vote/${id}`, { method: "POST" });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Vote could not be saved.");
        }

        voteNumber.textContent = Number(data.votes).toLocaleString();
        voteCount.dataset.votes = data.votes;
        card.classList.add("is-voted");
        window.setTimeout(() => card.classList.remove("is-voted"), 220);
        updateTotalVotes();
        setStatus(`Vote saved for ${data.name}`);
    } catch (error) {
        setStatus(error.message || "Vote failed. Please try again.", true);
    } finally {
        voteLocks.delete(id);
        button.disabled = false;
    }
}

document.addEventListener("DOMContentLoaded", loadCoffees);
