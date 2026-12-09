import HeroSection from "../../components/home/HeroSection";
import CampaignBanner from "../../components/home/CampaignBanner";
import CategorySection from "../../components/home/CategorySection";
import ProductSection from "../../components/home/ProductSection";
import FeaturedBrands from "../../components/home/FeaturedBrands";
import TrustStrip from "../../components/home/TrustStrip";
import CountdownSection from "../../components/home/CountdownSection";
import ShopTheLook from "../../components/home/ShopTheLook";
import "../../styles/home.css";

const newArrivalFilter = { is_new_arrival: true };
const trendingFilter = { is_trending: true };

function HomePage() {
  return (
    <main className="home-page">
      <HeroSection />

      <div className="home-container">
        <CategorySection />

        <div className="campaign-grid">
          <CampaignBanner
            image="/images/luxelane/campaign-clothing.jpg"
            eyebrow="THE WARDROBE EDIT"
            title="Pieces to live in."
            description="Explore fashion for every version of you."
            link="/shop?category=clothing"
            label="Shop clothing"
          />

          <CampaignBanner
            image="/images/luxelane/campaign-beauty.jpg"
            eyebrow="THE BEAUTY EDIT"
            title="Your beauty, your rules."
            description="Find the finishing touches to your routine."
            link="/shop?category=beauty"
            label="Shop beauty"
          />
        </div>

        <ProductSection
          eyebrow="JUST LANDED"
          title="New arrivals"
          description="Fresh finds, recently added to the collection."
          filter={newArrivalFilter}
        />

        <TrustStrip />

        <ProductSection
          eyebrow="THE LUXELANE FAVOURITES"
          title="Trending now"
          description="A closer look at the pieces getting attention."
          filter={trendingFilter}
        />

        <FeaturedBrands />

        <CountdownSection />

        <ShopTheLook />
      </div>
    </main>
  );
}

export default HomePage;