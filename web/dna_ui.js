import { app } from "../../scripts/app.js";

app.registerExtension({
    name: "ProceduralDNA.DecoderUI",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== "UniversalDNADecoder") return;

        const syncWidgetStates = (node) => {
            const randomWidget = node.widgets?.find((w) => w.name === "random_sequence");
            const seedWidget = node.widgets?.find((w) => w.name === "random_seed");
            const dnaWidget = node.widgets?.find((w) => w.name === "dna_sequence");
            const dnaInput = node.inputs?.find((inp) => inp.name === "dna_sequence");

            if (!randomWidget || !dnaWidget) return;

            const isSlotted = Boolean(dnaInput && dnaInput.link !== null);

            if (isSlotted) {
                randomWidget.value = false;
                randomWidget.disabled = true;
                if (seedWidget) seedWidget.disabled = true;
                dnaWidget.disabled = true;
            } else {
                randomWidget.disabled = false;
                const isRandom = Boolean(randomWidget.value);
                if (seedWidget) seedWidget.disabled = !isRandom;
                dnaWidget.disabled = isRandom;
            }
        };

        const origNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            origNodeCreated?.apply(this, arguments);

            const randomWidget = this.widgets?.find((w) => w.name === "random_sequence");
            if (randomWidget) {
                const origCallback = randomWidget.callback;
                randomWidget.callback = (val) => {
                    origCallback?.call(randomWidget, val);
                    syncWidgetStates(this);
                };
            }

            setTimeout(() => syncWidgetStates(this), 0);
        };

        const origConnectionsChange = nodeType.prototype.onConnectionsChange;
        nodeType.prototype.onConnectionsChange = function () {
            origConnectionsChange?.apply(this, arguments);
            syncWidgetStates(this);
        };

        const origConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function () {
            origConfigure?.apply(this, arguments);
            setTimeout(() => syncWidgetStates(this), 0);
        };
    },
});