<script lang="ts">
    import { onMount } from "svelte";
    import GameCard from "./GameCard.svelte";
    import LoadingSkeleton from "./LoadingSkeleton.svelte";
    import ErrorMessage from "./ErrorMessage.svelte";
    import EmptyState from "./EmptyState.svelte";

    interface GameCardData {
        id: number;
        title: string;
        description: string;
        publisher_name?: string;
        category_name?: string;
    }

    interface GameApiResponse {
        id: number;
        title: string;
        description: string;
        publisher: { id: number; name: string } | null;
        category: { id: number; name: string } | null;
    }

    interface FilterOption {
        id: number;
        name: string;
    }

    let { games = $bindable([]) }: { games?: GameCardData[] } = $props();
    let categories = $state<FilterOption[]>([]);
    let publishers = $state<FilterOption[]>([]);
    let selectedCategoryId = $state("");
    let selectedPublisherId = $state("");
    let loading = $state(true);
    let error = $state<string | null>(null);

    const mapGameForCard = (game: GameApiResponse): GameCardData => ({
        id: game.id,
        title: game.title,
        description: game.description,
        category_name: game.category?.name,
        publisher_name: game.publisher?.name
    });

    const buildGamesUrl = () => {
        const params = new URLSearchParams();
        if (selectedCategoryId) {
            params.set("categoryId", selectedCategoryId);
        }
        if (selectedPublisherId) {
            params.set("publisherId", selectedPublisherId);
        }

        const queryString = params.toString();
        return queryString ? `/api/games?${queryString}` : "/api/games";
    };

    const fetchGames = async () => {
        loading = true;
        error = null;

        try {
            const response = await fetch(buildGamesUrl());
            if(response.ok) {
                const gamesResponse: GameApiResponse[] = await response.json();
                games = gamesResponse.map(mapGameForCard);
            } else {
                error = `Failed to fetch data: ${response.status} ${response.statusText}`;
            }
        } catch (err) {
            error = `Error: ${err instanceof Error ? err.message : String(err)}`;
        } finally {
            loading = false;
        }
    };

    const fetchFilterOptions = async () => {
        try {
            const [categoriesResponse, publishersResponse] = await Promise.all([
                fetch("/api/categories"),
                fetch("/api/publishers")
            ]);

            if (!categoriesResponse.ok || !publishersResponse.ok) {
                throw new Error("Failed to load filter options");
            }

            categories = await categoriesResponse.json();
            publishers = await publishersResponse.json();
        } catch (err) {
            error = `Error: ${err instanceof Error ? err.message : String(err)}`;
        }
    };

    const onCategoryChange = async (event: Event) => {
        selectedCategoryId = (event.target as HTMLSelectElement).value;
        await fetchGames();
    };

    const onPublisherChange = async (event: Event) => {
        selectedPublisherId = (event.target as HTMLSelectElement).value;
        await fetchGames();
    };

    const clearFilters = async () => {
        selectedCategoryId = "";
        selectedPublisherId = "";
        await fetchGames();
    };

    onMount(() => {
        fetchFilterOptions();
        fetchGames();
    });
</script>

<div>
    <h2 class="text-2xl font-medium mb-6 text-slate-100">Featured Games</h2>

    <div class="mb-6 grid grid-cols-1 md:grid-cols-3 gap-4" data-testid="games-filters">
        <label class="flex flex-col gap-2 text-sm text-slate-200">
            <span>Category</span>
            <select
                class="bg-slate-800 border border-slate-700 rounded-md px-3 py-2 text-slate-100"
                data-testid="filter-category-select"
                value={selectedCategoryId}
                onchange={onCategoryChange}
            >
                <option value="">All categories</option>
                {#each categories as category (category.id)}
                    <option value={String(category.id)}>{category.name}</option>
                {/each}
            </select>
        </label>

        <label class="flex flex-col gap-2 text-sm text-slate-200">
            <span>Publisher</span>
            <select
                class="bg-slate-800 border border-slate-700 rounded-md px-3 py-2 text-slate-100"
                data-testid="filter-publisher-select"
                value={selectedPublisherId}
                onchange={onPublisherChange}
            >
                <option value="">All publishers</option>
                {#each publishers as publisher (publisher.id)}
                    <option value={String(publisher.id)}>{publisher.name}</option>
                {/each}
            </select>
        </label>

        <div class="flex items-end">
            <button
                type="button"
                class="w-full md:w-auto bg-slate-700 hover:bg-slate-600 disabled:opacity-50 disabled:cursor-not-allowed text-slate-100 font-medium px-4 py-2 rounded-md transition-colors"
                data-testid="clear-filters-button"
                onclick={clearFilters}
                disabled={!selectedCategoryId && !selectedPublisherId}
            >
                Clear filters
            </button>
        </div>
    </div>
    
    {#if loading}
        <LoadingSkeleton count={6} />
    {:else if error}
        <ErrorMessage error={error} />
    {:else if games.length === 0}
        <div data-testid="empty-state">
            <EmptyState message="No games available for the selected filters." />
        </div>
    {:else}
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6" data-testid="games-grid">
            {#each games as game (game.id)}
                <GameCard {game} />
            {/each}
        </div>
    {/if}
</div>
