import {
  Feather,
  Sparkles,
  SlidersHorizontal,
  CheckCheck,
  Github,
} from "lucide-react";

export function Landing({
  open,
}: {
  open: (view: "studio" | "models") => void;
}) {
  return (
    <div className="landing">
      <nav className="landing-nav">
        <a className="brand" href="#">
          <span className="logo">
            <Feather size={24} />
          </span>
          clearline.
        </a>
        <div>
          <button onClick={() => open("models")}>Our models</button>
          <a href="https://github.com/KrishnasaiBitra/plag_check">GitHub</a>
          <button className="generate" onClick={() => open("studio")}>
            Open writing studio
          </button>
        </div>
      </nav>
      <main className="landing-main">
        <section className="hero">
          <span className="eyebrow">YOUR IDEAS. YOUR VOICE.</span>
          <h1>
            Good writing sounds
            <br />
            like <em>you.</em>
          </h1>
          <p>
            Turn a stiff first draft into clear, natural language. Keep your
            meaning, choose your tone, and make every sentence your own.
          </p>
          <button className="generate" onClick={() => open("studio")}>
            <Sparkles size={19} /> Start writing
          </button>
          <span className="hero-caption">
            Open source · Local-first · Free to self-host
          </span>
          <div className="example-preview">
            <div className="preview-title">
              <span>A SMALL CHANGE IN HOW IT SOUNDS</span>
              <span>Editorial example</span>
            </div>
            <div className="example-columns">
              <article>
                <span>FIRST DRAFT</span>
                <p>
                  In order to facilitate a more productive discussion, it would
                  be beneficial if everyone could review the document prior to
                  the meeting.
                </p>
              </article>
              <article>
                <span>WITH A LITTLE CLARITY</span>
                <p>
                  Please read the document before the meeting so we can have a
                  more useful discussion.
                </p>
              </article>
            </div>
            <div className="example-foot">
              Illustrative edit written for this page. Model output will vary.
            </div>
          </div>
        </section>
        <section className="landing-features">
          <article>
            <SlidersHorizontal />
            <h2>Set the tone</h2>
            <p>
              Keep it natural, make it professional, or bring a warmer voice to
              an email.
            </p>
          </article>
          <article>
            <Feather />
            <h2>Stay in the edit</h2>
            <p>
              Compare changes, refine a passage, and make your final edits
              before you copy.
            </p>
          </article>
          <article>
            <CheckCheck />
            <h2>Keep the details</h2>
            <p>
              Review flags for changed numbers, quotations, links, and
              citations.
            </p>
          </article>
        </section>
        <section className="model-story">
          <div>
            <span className="eyebrow">A MODEL YOU CAN BUILD ON</span>
            <h2>
              Meet the Clearline
              <br />
              training project.
            </h2>
            <p>
              Clearline v1 is our experimental rewriting model project. Train a
              LoRA adapter on original, reviewed writing pairs and connect the
              resulting weights to the studio.
            </p>
            <button onClick={() => open("models")}>
              View model availability
            </button>
          </div>
          <div className="training-note">
            <span className="model-label">CLEARLINE v1</span>
            <h3>Learn your editing style.</h3>
            <p>Original draft</p>
            <div className="sample-line">
              We are writing to inform you that…
            </div>
            <p>Reviewed rewrite</p>
            <div className="sample-line revised-line">Here’s an update on…</div>
            <small>Training status comes from the installed model files.</small>
          </div>
        </section>
        <section className="faq">
          <h2>A few things to know</h2>
          <details>
            <summary>Can I use it for free?</summary>
            <p>
              The code is free to run on your own hardware. A running model is
              required to generate text. Hosting providers may charge for
              compute.
            </p>
          </details>
          <details>
            <summary>
              Does Clearline already have trained custom weights?
            </summary>
            <p>
              The model page shows what is installed. Clearline v1 becomes
              selectable after its training workflow has produced weights and
              those files have been installed. Its quality needs evaluation.
            </p>
          </details>
          <details>
            <summary>Will it preserve every detail?</summary>
            <p>
              Review each rewrite for meaning and accuracy. Automatic checks can
              flag some changed details, but human review is still needed.
            </p>
          </details>
        </section>
        <footer>
          <span>clearline. — Writing with room to breathe.</span>
          <a href="https://github.com/KrishnasaiBitra/plag_check">
            <Github size={15} /> Source code
          </a>
        </footer>
      </main>
    </div>
  );
}

export type ModelInfo = {
  id: string;
  name: string;
  kind: string;
  description: string;
  available: boolean;
  reason: string | null;
};
export function ModelPage({
  models,
  open,
}: {
  models: ModelInfo[];
  open: () => void;
}) {
  return (
    <main className="model-page">
      <button onClick={open}>Back to writing studio</button>
      <span className="eyebrow">MODELS & TRAINING</span>
      <h1>Know what’s doing the writing.</h1>
      <p>Availability reflects the model files and runtime on your server.</p>
      <div className="model-grid">
        {models.length ? (
          models.map((model) => (
            <article key={model.id}>
              <span className="model-label">
                {model.available ? "Available" : "Setup required"}
              </span>
              <h2>{model.name}</h2>
              <small>{model.kind}</small>
              <p>{model.description}</p>
              {model.reason && <div className="setup-note">{model.reason}</div>}
            </article>
          ))
        ) : (
          <div className="setup-note">
            Start the backend to check installed models.
          </div>
        )}
      </div>
      <section className="training-instructions">
        <h2>Train Clearline v1 in Google Colab</h2>
        <ol>
          <li>Open the project notebook and sign in to Google.</li>
          <li>Select a free GPU runtime when available.</li>
          <li>
            Run the cells to check the GPU, prepare the data, train, and
            evaluate.
          </li>
          <li>
            Download the adapter and install it in the local model folder.
          </li>
        </ol>
        <a
          className="primary-link"
          href="https://colab.research.google.com/github/KrishnasaiBitra/plag_check/blob/main/training/Clearline_Training.ipynb"
          target="_blank"
          rel="noreferrer"
        >
          Open training notebook
        </a>
        <p>
          The included seed pairs are synthetic examples for an experimental
          first run. Expand them with reviewed writing before judging quality.
        </p>
      </section>
    </main>
  );
}
