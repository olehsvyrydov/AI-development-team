# Lens — frontend: the browser, the frameworks, Node.js and React Native

Questions for a change to a user interface or to JavaScript on a server, with the evidence that settles each.
They add to the three general lenses what is specific to this stack. The commands are in `node-diagnostics.md`;
the frameworks themselves are described in the frontend skill
(`../../../../development/frontend/react/frontend-developer/references/`: `react-expertise.md`, `angular.md`,
`vue.md`).

## In the browser

| Ask | Evidence that settles it |
|---|---|
| Does text from outside reach the page as markup? React `dangerouslySetInnerHTML`, Angular `bypassSecurityTrust…` and `[innerHTML]`, Vue `v-html`, `element.innerHTML`, a `href` or `src` built from input (`javascript:`). | The value with markup in it, rendered; the search for each sink in the change |
| Where is the credential kept, and what can read it? A token in `localStorage` is read by any script on the page. | The storage call, and what the design says about scripts from third parties |
| Does a handler of `message` events check `event.origin`? Does `postMessage` name its target origin? | The handler, by line; the call with `'*'` |
| Is a redirect or a link target taken from the query or from a response? | The request that sends the user elsewhere |
| Does a request that changes state rely on a cookie alone? | The same request sent from another origin |
| Does the change loosen the content security policy, or add an inline script or a new origin? | The header before and after |
| Does anything secret end up in the bundle: a key, an internal URL, a feature flag's hidden branch? | The search of the built files |

## Rendering and speed

| Ask | Evidence that settles it |
|---|---|
| Is there a stated budget, and does the change touch what it measures: the largest paint, the response to input, layout shift? | The budget, and a measurement before and after on the same page |
| How much does the change add to what is downloaded first? | The compressed size of each built file before and after; the new dependency and its size |
| Is a large dependency loaded for a route that seldom needs it? | The import, and whether it is split |
| Does a list render every row? | The row count at the largest input, and whether rows are virtualised |
| Does server-rendered markup match what the client renders first? | The hydration warning in the console; a value that differs between server and client, such as a date |
| Is an image sized, lazy below the fold, and in a modern format? | The element, and the layout shift it causes |

## State and effects

| Framework | Ask | Evidence that settles it |
|---|---|---|
| React | Does an effect list everything it reads? Does it clean up its subscription, timer or request? Can a slow response overwrite a newer one? | The lint rule for effect dependencies; the unmount, and the two responses out of order |
| React | Is state derived in an effect that could be computed while rendering? Is a key an index in a list that reorders? | The extra render; the row that keeps another row's state |
| React | Is memoisation there because a measurement asked for it? | The profiler before and after; otherwise it is complexity |
| Angular | Is every subscription ended: `async` pipe, `takeUntilDestroyed`, or an explicit unsubscribe? | The component destroyed and the stream still firing |
| Angular | Does an `OnPush` component receive a mutated object? Is a function called from a template on every check? | The view that does not update; the call count for one interaction |
| Angular | Is a signal written inside a computation, or state shared through a service with no owner? | The write, by line; the two components that change it |
| Vue | Is reactivity lost by destructuring a reactive object or replacing it? Does a watcher change what it watches? | The value that no longer updates; the loop |
| Vue | Is a `v-for` keyed, and is `v-if` used with it on one element? | The template line |
| Any | Does every request have a loading, an empty and an error state on screen? Is a failed request retried or reported? | Each state, shown; the request failed on purpose |
| Any | Is server data copied into local state and then stale? | Two views of one record after an edit |

## Accessibility

An automatic check finds a minority of the defects: it is the first pass, and the keyboard is the second.

| Ask | Evidence that settles it |
|---|---|
| Can every action be reached and done with the keyboard alone, in an order that follows the screen? | The walk-through with Tab, Enter, Space and Escape |
| Is focus visible, moved into a dialog when it opens, kept inside it, and returned when it closes? | The dialog, opened and closed from the keyboard |
| Does every control have a name that a screen reader announces: a label, text, or `aria-label`? | The accessibility tree of the changed component |
| Is a native element used where one exists, in place of a `div` with a click handler? | The element, by line |
| Is meaning carried by colour alone? Does text meet the contrast ratio of the level the project claims? | The measured ratio |
| Is a change of content announced: an error, a result count, a toast? | The live region |

## TypeScript

| Ask | Evidence that settles it |
|---|---|
| Where does a value enter untyped: a response, storage, a message, `JSON.parse`? Is it validated there, or cast? | The cast, and what happens with another shape at run time |
| Does `any`, a non-null `!` or `as` silence the compiler on a path that can fail? | The compiler and the linter with the review's flags |
| Does a switch over a union handle every member, and fail to compile when one is added? | The exhaustiveness rule; a member added in a scratch copy |
| Is a promise left unawaited, so that its failure is lost? | The rule for floating promises |

## Node.js as a server

| Ask | Evidence that settles it |
|---|---|
| Does a request run synchronous work that grows with its input: parsing, hashing, a regular expression, `fs.*Sync`? | The delay of the event loop under that request |
| Is a stream piped with its errors handled and its back-pressure respected, or read whole into memory? | Memory in use while a large body arrives |
| What happens to a rejected promise nobody awaits, and to an error thrown in a callback? | The process after that failure: gone, or silently wrong |
| Can input set `__proto__`, `constructor` or `prototype` through a merge, a path setter or a query parser? | The request that changes an object it does not own |
| Does the server fetch a URL that a caller gives? Does it build a path or a shell command from input? | The URL of an internal address; `../` in the path; `;` in the argument |
| Is a limit set on body size, on time for each request and on concurrent work? | The request that exceeds each |
| Is a secret read from the environment at start and never logged or sent to the client? | The search for where it is formatted |
| Which module system is used, and does a dependency load in it? | The start of the built artifact |

## React Native

| Ask | Evidence that settles it |
|---|---|
| Is a long list a virtualised list with stable keys and a row that does not re-render for every change? | The frame rate while scrolling the largest list |
| What crosses to native code on every frame or every scroll event? | The call, and whether it can run on the native side |
| Where is a credential stored: the platform's keychain or keystore, or plain storage? | The storage call |
| Does a deep link reach a screen that assumes a signed-in user, or carry a value that is trusted? | The link opened signed out, and with another user's id |
| Is a permission asked when it is needed, with a path for refusal? | The feature with the permission refused |
| Can an update delivered over the air change native behaviour or bypass the store's review? | What the update channel may change |
| Does the change behave on both platforms and on a small screen? | A run on each |

## Tests

| Ask | Evidence that settles it |
|---|---|
| Do tests find elements as a user does, by role and name, or by a class and a test id? | The query, by line |
| Is the network faked at its boundary, so that the component's own code runs? | What the test replaces |
| Does a test wait for what the user would see, or sleep? | The fixed delay |
| Is a critical flow covered end to end in a browser: sign-in, payment, the main task? | The flow, or its absence |
| Does a snapshot assert anything a reviewer can read? | The size of the snapshot |
