# Performance Checklist

Reference checklist for building fast applications. Measure before optimizing - never guess where the bottleneck is.

## Core Web Vitals Targets

- **LCP (Largest Contentful Paint):** <2.5s - the main content should be visible quickly
- **INP (Interaction to Next Paint):** <200ms - interactions should feel instant
- **CLS (Cumulative Layout Shift):** <0.1 - nothing should jump around after loading

## Frontend Performance

### Loading
- Lazy load routes and heavy components with dynamic imports / `React.lazy`
- Code split at route boundaries - users should not download code for pages they haven't visited
- Preload critical resources with `<link rel="preload">` for fonts, key images, critical CSS
- Use `loading="lazy"` on images below the fold
- Serve images in modern formats (WebP, AVIF) with appropriate sizing via `srcset`

### Rendering
- Virtualize long lists (100+ items) - don't render what's off-screen
- Debounce expensive computations triggered by user input (search, filtering, resize)
- Use `useMemo` / `useCallback` for expensive computations and stable callback references
- Avoid layout thrashing - batch DOM reads and writes separately
- Use CSS `contain` property for isolated UI sections to limit browser reflow scope

### Fonts
- Use `font-display: swap` to prevent invisible text during font loading
- Subset fonts to include only the characters you need
- Self-host fonts when possible to avoid third-party DNS lookups

## Backend Performance

### Queries
- Identify and eliminate N+1 queries - fetch related data in batches or joins
- Add database indexes for columns used in WHERE, JOIN, and ORDER BY clauses
- Use `EXPLAIN ANALYZE` to verify query plans before deploying new queries
- Paginate all list endpoints - never return unbounded result sets
- Cache query results that don't change frequently (user profiles, config, metadata)

### Caching
- Use appropriate cache layers: browser cache, CDN, application cache, database cache
- Set `Cache-Control` headers for static assets: `max-age=31536000, immutable` with hashed filenames
- Use `stale-while-revalidate` for content that can be slightly stale
- Invalidate caches explicitly on data changes - don't rely on TTL alone for critical data

### Connections
- Use connection pooling for database connections
- Keep-alive HTTP connections to upstream services
- Set appropriate timeouts - don't let slow dependencies block your entire server

## Bundle Analysis

- Run bundle analyzer regularly (`webpack-bundle-analyzer`, `rollup-plugin-visualizer`)
- Verify tree shaking is working - import from specific paths, not barrel files
- Eliminate dead code - unused components, feature flags for removed features
- Split vendor chunks from application code for better caching
- Target <200KB initial JavaScript (gzipped) for web applications

## Measurement Tools

- **Lighthouse** - automated performance audit in Chrome DevTools or CI
- **WebPageTest** - real-world performance testing with different devices and networks
- **Chrome DevTools Performance tab** - flame charts, layout shifts, long tasks
- **Server-side profiling** - use language-specific profilers (Node.js `--prof`, `clinic.js`)

## Golden Rules

- Never optimize without profiling data - intuition about performance is often wrong
- Measure in production-like conditions - dev mode adds overhead that skews results
- Set performance budgets and enforce them in CI
- Prefer architectural improvements (caching, pagination, lazy loading) over micro-optimizations
- The fastest code is code that doesn't run - eliminate unnecessary work first

## Database Performance

- Index columns used in filters, joins, and sorts - but don't over-index (slows writes)
- Use `EXPLAIN` to verify indexes are being used as expected
- Prefer specific column selection over `SELECT *`
- Use connection pooling with appropriate pool size (usually 2-5x CPU cores)
- Batch inserts and updates when processing multiple records
- Archive or partition large tables that grow indefinitely
