export const jsx = (type, props, key) => (typeof type === "function" ? type(props) : "");
export const jsxs = jsx;
export const Fragment = ({ children }) => (Array.isArray(children) ? children.flat(Infinity).join("\n\n") : children);
