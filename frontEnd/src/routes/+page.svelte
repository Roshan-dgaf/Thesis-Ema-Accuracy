<script lang="ts">
  // ---------- Types ----------
  type StrategyKey =
    | "tenandtwentysma"
    | "threeandsixema"
    | "rsiandmac"
    | "atrandmaccrossover"
    | "rsioversoldbounce"
    | "breakoutwithvolumeandrsi"
    | "volumediscrepancy";

  type StrategyRow = {
    Symbol: string;
    "From Date": string;
    "To Date": string;
    "Invest Amount": number | string;
    "Return Amount": number | string;
    "Return Percent": number | string;
    "Standard Deviation": number | string;
    Beta: number | string;
    "Sharpe Ratio": number | string;
    "Sortino Ratio": number | string;
    "Max Drawdown": number | string;
    "Annualized Return": number | string;
  };

  type StrategyResponse = {
    strategyReturn: StrategyRow[];
    bestCaseMS: string; // HTML
    worstCaseMS: string; // HTML
    histogram: string; // base64
    summaryMS: string; // HTML
  };

  // ---------- State ----------
  let loading = false;
  let errorMsg: string | null = null;
  let resultData: StrategyResponse | null = null;

  // Form model
  let strategy: StrategyKey | "" = "";
  let fromDate = "2014-01-01";
  let toDate = "2024-05-28";

  // ---------- Helpers ----------
  function ymdToDMY(d: string) {
    // '2024-05-28' -> '28/05/2024'
    if (!d) return "";
    const [y, m, day] = d.split("-");
    return `${day}/${m}/${y}`;
  }

  function fmtNum(n: number | string, opts: Intl.NumberFormatOptions = {}) {
    const num = typeof n === "string" ? Number(n) : n;
    if (Number.isNaN(num)) return String(n ?? "");
    return new Intl.NumberFormat(undefined, opts).format(num);
  }

  function pctColor(v: number | string) {
    const n = Number(v);
    if (Number.isNaN(n)) return "";
    if (n > 0) return "has-text-success";
    if (n < 0) return "has-text-danger";
    return "has-text-grey";
  }

  function chipClass(value: number | string) {
    const n = Number(value);
    if (Number.isNaN(n)) return "tag is-light";
    return n >= 0 ? "tag is-success is-light" : "tag is-danger is-light";
  }

  function validate(): string | null {
    if (!strategy) return "Please select a strategy.";
    if (!fromDate) return "Please choose a From Date.";
    if (!toDate) return "Please choose a To Date.";
    if (new Date(fromDate) > new Date(toDate))
      return "From Date must be earlier than To Date.";
    return null;
  }

  async function formSubmit() {
    errorMsg = null;
    const err = validate();
    if (err) {
      errorMsg = err;
      return;
    }

    loading = true;
    resultData = null;

    const from_dmy = ymdToDMY(fromDate);
    const to_dmy = ymdToDMY(toDate);

    const url = `http://127.0.0.1:8000/run_strategy?strategy=${strategy}&isDay=false&from_date=${encodeURIComponent(
      from_dmy,
    )}&to_date=${encodeURIComponent(to_dmy)}`;

    try {
      const resp = await fetch(url);
      if (!resp.ok) {
        throw new Error(`Server responded ${resp.status}`);
      }
      const data = (await resp.json()) as StrategyResponse;
      resultData = data;
    } catch (e: any) {
      errorMsg =
        e?.message ??
        "Something went wrong while fetching results. Please try again.";
    } finally {
      loading = false;
    }
  }
</script>

<section class="section bg-gradient">
  <div class="container">
    <!-- Header -->
    <div class="mb-5">
      <h1 class="title is-3">Backtest Strategies</h1>
      <p class="subtitle is-6">
        Run a strategy across your selected window and review performance &
        risk.
      </p>
    </div>

    <!-- Form Card -->
    <div class="card elevated mb-5">
      <div class="card-content">
        {#if errorMsg}
          <div class="notification is-danger is-light">
            <button class="delete" on:click={() => (errorMsg = null)}></button>
            {errorMsg}
          </div>
        {/if}

        <form on:submit|preventDefault={formSubmit}>
          <div class="columns is-multiline">
            <div class="column is-4">
              <div class="field">
                <label class="label" for="strategy-select"
                  >Select Strategy</label
                >
                <div class="control is-expanded">
                  <div class="select is-fullwidth">
                    <select
                      id="strategy-select"
                      bind:value={strategy}
                      name="strategy"
                      aria-label="Select Strategy"
                      required
                    >
                      <option value="">— Choose a strategy —</option>
                      <option value="tenandtwentysma"
                        >Ten &amp; Twenty SMA</option
                      >
                      <option value="threeandsixema">Three &amp; Six EMA</option
                      >
                      <option value="rsiandmac"
                        >RSI Divergence + MAC Crossover</option
                      >
                      <option value="atrandmaccrossover"
                        >ATR Stop-Loss + MAC Crossover</option
                      >
                      <option value="rsioversoldbounce"
                        >RSI Oversold Bounce</option
                      >
                      <option value="breakoutwithvolumeandrsi"
                        >Breakout + Volume &amp; RSI</option
                      >
                      <option value="volumediscrepancy"
                        >Volume Discrepancy</option
                      >
                    </select>
                  </div>
                </div>
                <p class="help is-tip">
                  Pick a rule set to simulate signals & trades.
                </p>
              </div>
            </div>

            <div class="column is-3">
              <div class="field">
                <label class="label" for="from-date">From Date</label>
                <div class="control">
                  <input
                    class="input"
                    id="from-date"
                    type="date"
                    bind:value={fromDate}
                    max={toDate}
                    required
                  />
                </div>
              </div>
            </div>

            <div class="column is-3">
              <div class="field">
                <label class="label" for="to-date">To Date</label>
                <div class="control">
                  <input
                    class="input"
                    id="to-date"
                    type="date"
                    bind:value={toDate}
                    min={fromDate}
                    required
                  />
                </div>
              </div>
            </div>

            <div class="column is-2">
              <div class="field">
                <label class="label">&nbsp;</label>
                <div class="control">
                  <button
                    class="button is-link is-fullwidth"
                    disabled={loading}
                  >
                    {#if loading}
                      <span class="icon is-small"
                        ><i class="fas fa-spinner fa-pulse"></i></span
                      >
                      <span>Running…</span>
                    {:else}
                      <span class="icon is-small"
                        ><i class="fas fa-play"></i></span
                      >
                      <span>Run</span>
                    {/if}
                  </button>
                </div>
              </div>
            </div>
          </div>
        </form>

        {#if loading}
          <!-- skeleton -->
          <div
            class="skeleton"
            style="height: 10px; width: 40%; margin: 12px 0;"
          ></div>
          <div class="skeleton" style="height: 220px;"></div>
        {/if}
      </div>
    </div>

    <!-- Results -->
    {#if !loading}
      {#if !resultData}
        <div class="card elevated">
          <div class="card-content">
            <p class="has-text-grey">
              Select a strategy and date range, then click <strong>Run</strong> to
              see results.
            </p>
          </div>
        </div>
      {:else}
        <!-- Performance Table -->
        <div class="card elevated mb-5">
          <div class="card-content">
            <div class="level">
              <div class="level-left">
                <div class="level-item">
                  <p class="title is-5">Strategy Results</p>
                </div>
              </div>
              <div class="level-right">
                <div class="level-item">
                  <span class="tag is-link is-light"
                    >Window: {fromDate} → {toDate}</span
                  >
                </div>
              </div>
            </div>

            <div class="table-wrapper">
              <table
                class="table is-bordered is-striped is-hoverable is-fullwidth"
              >
                <thead>
                  <tr>
                    <th>Symbol</th>
                    <th>From</th>
                    <th>To</th>
                    <th>Invest</th>
                    <th>Return</th>
                    <th>Return %</th>
                    <th>Std Dev</th>
                    <th>Beta</th>
                    <th>Sharpe</th>
                    <th>Sortino</th>
                    <th>Max DD</th>
                    <th>Annualized</th>
                    <th class="has-text-centered">Detail</th>
                  </tr>
                </thead>
                <tbody>
                  {#each resultData.strategyReturn as item}
                    <tr>
                      <td><strong>{item["Symbol"]}</strong></td>
                      <td>{item["From Date"]}</td>
                      <td>{item["To Date"]}</td>
                      <td class="metric"
                        >Rs. {fmtNum(item["Invest Amount"], {
                          maximumFractionDigits: 0,
                        })}</td
                      >
                      <td class="metric"
                        >Rs. {fmtNum(item["Return Amount"], {
                          maximumFractionDigits: 0,
                        })}</td
                      >
                      <td class={pctColor(item["Return Percent"])}>
                        <span class={chipClass(item["Return Percent"])}>
                          {fmtNum(item["Return Percent"], {
                            maximumFractionDigits: 2,
                          })}%
                        </span>
                      </td>
                      <td
                        >{fmtNum(item["Standard Deviation"], {
                          maximumFractionDigits: 3,
                        })}</td
                      >
                      <td
                        >{fmtNum(item["Beta"], {
                          maximumFractionDigits: 3,
                        })}</td
                      >
                      <td
                        >{fmtNum(item["Sharpe Ratio"], {
                          maximumFractionDigits: 3,
                        })}</td
                      >
                      <td
                        >{fmtNum(item["Sortino Ratio"], {
                          maximumFractionDigits: 3,
                        })}</td
                      >
                      <td
                        class={pctColor(
                          -Math.abs(Number(item["Max Drawdown"])),
                        )}
                      >
                        {fmtNum(item["Max Drawdown"], {
                          maximumFractionDigits: 2,
                        })}%
                      </td>
                      <td class={pctColor(item["Annualized Return"])}>
                        {fmtNum(item["Annualized Return"], {
                          maximumFractionDigits: 2,
                        })}%
                      </td>
                      <td class="has-text-centered">
                        <a
                          class="button is-small is-light"
                          href={`/singleStock/${item["Symbol"]}`}
                        >
                          View
                        </a>
                      </td>
                    </tr>
                  {/each}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <!-- Monte Carlo Cards -->
        <div class="columns is-multiline">
          <div class="column is-6">
            <div class="card elevated">
              <header class="card-header">
                <p class="card-header-title">Monte Carlo — Best Case</p>
              </header>
              <div class="card-content">
                {@html resultData.bestCaseMS}
              </div>
            </div>
          </div>

          <div class="column is-6">
            <div class="card elevated">
              <header class="card-header">
                <p class="card-header-title">Monte Carlo — Worst Case</p>
              </header>
              <div class="card-content">
                {@html resultData.worstCaseMS}
              </div>
            </div>
          </div>

          <div class="column is-12">
            <div class="card elevated">
              <header class="card-header">
                <p class="card-header-title">
                  Histogram of Monte Carlo Simulation
                </p>
              </header>
              <div class="card-content">
                <figure class="image">
                  <img
                    src={`data:image/png;base64,${resultData.histogram}`}
                    alt="Monte Carlo Simulation Histogram"
                    style="border-radius: 12px;"
                  />
                </figure>
              </div>
            </div>
          </div>

          <div class="column is-12">
            <div class="card elevated">
              <header class="card-header">
                <p class="card-header-title">Summary</p>
              </header>
              <div class="card-content">
                {@html resultData.summaryMS}
              </div>
            </div>
          </div>
        </div>
      {/if}
    {/if}
  </div>
</section>

<!-- Font Awesome (optional, for spinner/play icons) -->
<link
  rel="stylesheet"
  href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"
/>

<section class="section bg-dark">
  <div class="container">
    <!-- everything else stays same -->
  </div>
</section>

<style>
  .section.bg-dark {
    background: #000; /* pure black */
    color: #f5f5f5; /* light text for contrast */
    min-height: 100vh;
  }

  /* Card adjustments for dark mode */
  .card.elevated {
    background: #111;
    border-radius: 14px;
    box-shadow: 0 10px 25px rgba(0, 0, 0, 0.6);
    color: #f5f5f5;
  }

  .card-header,
  .card-header-title {
    background: #111;
    color: #f5f5f5;
  }

  /* Table dark mode */
  .table-wrapper {
    max-height: 60vh;
    overflow: auto;
    border: 1px solid #333;
    border-radius: 12px;
  }
  .table {
    background: #111;
    color: #e5e5e5;
  }
  .table thead th {
    background: #222;
    color: #f5f5f5;
  }
  .table tbody tr:hover {
    background: #1c1c1c;
  }

  /* Notifications */
  .notification.is-danger.is-light {
    background: #2a0000;
    color: #ffb3b3;
  }
</style>
