function initConceptGraph() {
  var container = document.getElementById("concept-graph");
  if (!container || typeof vis === "undefined") return;
  if (container.dataset.graphInit === "1") return;
  container.dataset.graphInit = "1";

  var dataUrl = new URL("../assets/graph_data.json", window.location.href).href;

  fetch(dataUrl)
    .then(function (r) { return r.json(); })
    .then(function (data) {
      var groupColors = {
        sec3: "#4f9da6",
        sec83: "#d98e49",
        paper: "#7a7a7a",
        blog: "#a65d8f",
        root: "#7a7a7a",
      };

      var nodes = new vis.DataSet(
        data.nodes.map(function (n) {
          return {
            id: n.id,
            label: n.label,
            title: n.title || n.label,
            group: n.group,
            value: 1 + n.connections,
            color: groupColors[n.group] || "#7a7a7a",
            font: { color: "#1a1a1a", strokeWidth: 3, strokeColor: "#ffffff" },
            path: n.path,
          };
        })
      );

      var edges = new vis.DataSet(data.edges);

      var network = new vis.Network(
        container,
        { nodes: nodes, edges: edges },
        {
          nodes: {
            shape: "dot",
            scaling: {
              min: 6,
              max: 28,
              label: { enabled: true, min: 10, max: 20 },
            },
            borderWidth: 1,
          },
          edges: {
            color: { color: "#9a9a9a", opacity: 0.3 },
            width: 0.5,
            smooth: { type: "continuous" },
          },
          physics: {
            solver: "forceAtlas2Based",
            forceAtlas2Based: { gravitationalConstant: -90, springLength: 140, springConstant: 0.02, avoidOverlap: 0.8 },
            stabilization: { iterations: 200 },
          },
          interaction: { hover: true, tooltipDelay: 150 },
        }
      );

      network.on("click", function (params) {
        if (params.nodes.length === 0) return;
        var node = nodes.get(params.nodes[0]);
        if (!node || !node.path) return;
        var slug = node.path.replace(/\.md$/, "");
        var target = new URL("../" + slug + "/", window.location.href).href;
        window.location.href = target;
      });
    })
    .catch(function (err) {
      container.textContent = "No se pudo cargar el grafo: " + err;
    });
}

if (window.document$) {
  document$.subscribe(function () {
    initConceptGraph();
  });
} else {
  document.addEventListener("DOMContentLoaded", initConceptGraph);
}
